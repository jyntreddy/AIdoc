"""RAG pipeline for question answering."""

from typing import List, Dict, Any, Optional
from uuid import UUID

from .vectorstore import VectorStore
from .retriever import Retriever
from ..services.llm_service import LLMService
from ..core.logging import get_logger

logger = get_logger(__name__)


class RAGPipeline:
    """
    Complete RAG pipeline for document Q&A.
    
    Combines:
    - Vector retrieval
    - Context assembly
    - LLM generation
    - Source attribution
    """

    def __init__(
        self,
        vectorstore: VectorStore = None,
        llm_service: LLMService = None
    ):
        """
        Initialize RAG pipeline.
        
        Args:
            vectorstore: Vector store instance
            llm_service: LLM service instance
        """
        self.vectorstore = vectorstore or VectorStore()
        self.retriever = Retriever(self.vectorstore)
        self.llm_service = llm_service or LLMService()
        
        logger.info("Initialized RAG pipeline")

    async def query(
        self,
        question: str,
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        include_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Query the RAG system.
        
        Args:
            question: User question
            top_k: Number of chunks to retrieve
            filter: Metadata filter for retrieval
            conversation_history: Previous messages
            include_sources: Whether to include source information
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        try:
            # Step 1: Retrieve relevant chunks
            logger.info(f"Retrieving context for question: {question[:100]}")
            chunks = await self.retriever.retrieve(
                query=question,
                top_k=top_k,
                filter=filter
            )
            
            if not chunks:
                logger.warning("No relevant chunks found")
                return {
                    "answer": "I couldn't find any relevant information to answer your question.",
                    "sources": [],
                    "retrieved_chunks": [],
                    "confidence": 0.0
                }
            
            # Step 2: Format context
            context = self.retriever.format_context(
                chunks,
                include_metadata=False  # Clean context for LLM
            )
            
            # Step 3: Generate answer using LLM
            logger.info("Generating answer with LLM")
            answer = await self.llm_service.answer_question(
                question=question,
                context=context,
                conversation_history=conversation_history
            )
            
            # Step 4: Prepare response
            response = {
                "answer": answer,
                "sources": [],
                "retrieved_chunks": [],
                "confidence": self._calculate_confidence(chunks)
            }
            
            # Step 5: Add source information if requested
            if include_sources:
                response["sources"] = self._format_sources(chunks)
                response["retrieved_chunks"] = [
                    {
                        "content": chunk["content"],
                        "document_id": chunk.get("document_id"),
                        "chunk_index": chunk.get("chunk_index"),
                        "score": chunk.get("score")
                    }
                    for chunk in chunks
                ]
            
            logger.info("Successfully generated RAG response")
            return response
            
        except Exception as e:
            logger.error(f"Error in RAG query: {str(e)}", exc_info=True)
            return {
                "answer": "An error occurred while processing your question.",
                "sources": [],
                "retrieved_chunks": [],
                "confidence": 0.0,
                "error": str(e)
            }

    async def query_document(
        self,
        question: str,
        document_id: UUID,
        top_k: int = 5,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Query a specific document.
        
        Args:
            question: User question
            document_id: Document to query
            top_k: Number of chunks to retrieve
            conversation_history: Previous messages
            
        Returns:
            Answer with sources from the specified document
        """
        return await self.query(
            question=question,
            top_k=top_k,
            filter={"document_id": str(document_id)},
            conversation_history=conversation_history,
            include_sources=True
        )

    async def multi_document_query(
        self,
        question: str,
        document_ids: List[UUID],
        top_k_per_doc: int = 3,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Query across multiple documents.
        
        Args:
            question: User question
            document_ids: List of document IDs
            top_k_per_doc: Results per document
            conversation_history: Previous messages
            
        Returns:
            Answer with sources from all specified documents
        """
        try:
            # Retrieve from each document
            all_chunks = []
            for doc_id in document_ids:
                chunks = await self.retriever.retrieve(
                    query=question,
                    top_k=top_k_per_doc,
                    filter={"document_id": str(doc_id)}
                )
                all_chunks.extend(chunks)
            
            # Sort by score and limit total
            all_chunks.sort(key=lambda x: x.get("score", 0), reverse=True)
            all_chunks = all_chunks[:top_k_per_doc * len(document_ids)]
            
            # Format context and generate answer
            context = self.retriever.format_context(all_chunks, include_metadata=False)
            answer = await self.llm_service.answer_question(
                question=question,
                context=context,
                conversation_history=conversation_history
            )
            
            return {
                "answer": answer,
                "sources": self._format_sources(all_chunks),
                "retrieved_chunks": all_chunks,
                "documents_searched": len(document_ids),
                "confidence": self._calculate_confidence(all_chunks)
            }
            
        except Exception as e:
            logger.error(f"Error in multi-document query: {str(e)}", exc_info=True)
            raise

    def _format_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format chunk information as sources."""
        sources = []
        seen_docs = set()
        
        for chunk in chunks:
            doc_id = chunk.get("document_id")
            if doc_id and doc_id not in seen_docs:
                sources.append({
                    "document_id": doc_id,
                    "relevance_score": chunk.get("score", 0),
                    "excerpt": chunk["content"][:200] + "..." if len(chunk["content"]) > 200 else chunk["content"]
                })
                seen_docs.add(doc_id)
        
        return sources

    def _calculate_confidence(self, chunks: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on retrieval scores."""
        if not chunks:
            return 0.0
        
        # Average of top chunk scores
        scores = [chunk.get("score", 0) for chunk in chunks[:3]]
        return sum(scores) / len(scores) if scores else 0.0

    async def summarize_document(
        self,
        document_id: UUID,
        style: str = "concise"
    ) -> str:
        """
        Generate a summary of a document.
        
        Args:
            document_id: Document ID
            style: Summary style
            
        Returns:
            Document summary
        """
        try:
            # Retrieve chunks from the document
            chunks = await self.retriever.retrieve(
                query="summary overview main points",  # Generic query
                top_k=10,
                filter={"document_id": str(document_id)}
            )
            
            if not chunks:
                return "Unable to generate summary: no content found."
            
            # Combine chunk content
            full_text = " ".join([chunk["content"] for chunk in chunks])
            
            # Generate summary
            summary = await self.llm_service.summarize_text(
                text=full_text,
                style=style
            )
            
            return summary
            
        except Exception as e:
            logger.error(f"Error summarizing document: {str(e)}", exc_info=True)
            return "Error generating summary."
