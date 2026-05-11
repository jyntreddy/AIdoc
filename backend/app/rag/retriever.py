"""Retriever for RAG pipeline."""

from typing import List, Dict, Any, Optional
from uuid import UUID

from .vectorstore import VectorStore
from ..core.logging import get_logger

logger = get_logger(__name__)


class Retriever:
    """
    Retriever for fetching relevant context.
    
    Features:
    - Multi-query retrieval
    - Reranking
    - Metadata filtering
    - Context assembly
    """

    def __init__(self, vectorstore: VectorStore):
        """Initialize retriever."""
        self.vectorstore = vectorstore

    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
        score_threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter: Metadata filter
            score_threshold: Minimum similarity score
            
        Returns:
            List of retrieved chunks with metadata
        """
        try:
            # Perform search
            results = await self.vectorstore.search(
                query=query,
                top_k=top_k,
                filter=filter
            )
            
            # Apply score threshold if specified
            if score_threshold is not None:
                results = [r for r in results if r["score"] >= score_threshold]
            
            logger.info(f"Retrieved {len(results)} chunks for query")
            return results
            
        except Exception as e:
            logger.error(f"Error retrieving chunks: {str(e)}", exc_info=True)
            return []

    async def retrieve_with_context(
        self,
        query: str,
        top_k: int = 5,
        context_window: int = 1,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve chunks with surrounding context.
        
        Args:
            query: Search query
            top_k: Number of results
            context_window: Number of surrounding chunks to include
            filter: Metadata filter
            
        Returns:
            List of chunks with expanded context
        """
        try:
            # Get initial results
            results = await self.retrieve(query, top_k, filter)
            
            # TODO: Implement context window expansion
            # This would fetch surrounding chunks based on chunk_index
            # For now, return as-is
            
            return results
            
        except Exception as e:
            logger.error(f"Error retrieving with context: {str(e)}")
            return []

    async def multi_query_retrieve(
        self,
        queries: List[str],
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve using multiple query variations.
        
        Args:
            queries: List of query variations
            top_k: Total number of unique results to return
            filter: Metadata filter
            
        Returns:
            Deduplicated list of chunks
        """
        try:
            all_results = []
            seen_ids = set()
            
            for query in queries:
                results = await self.retrieve(query, top_k, filter)
                
                for result in results:
                    chunk_id = result["metadata"].get("chunk_id")
                    if chunk_id not in seen_ids:
                        all_results.append(result)
                        seen_ids.add(chunk_id)
            
            # Sort by score and limit
            all_results.sort(key=lambda x: x["score"], reverse=True)
            all_results = all_results[:top_k]
            
            logger.info(f"Multi-query retrieval: {len(all_results)} unique chunks")
            return all_results
            
        except Exception as e:
            logger.error(f"Error in multi-query retrieval: {str(e)}")
            return []

    def format_context(
        self,
        chunks: List[Dict[str, Any]],
        include_metadata: bool = True,
        separator: str = "\n\n---\n\n"
    ) -> str:
        """
        Format retrieved chunks into context string.
        
        Args:
            chunks: Retrieved chunks
            include_metadata: Whether to include metadata in formatting
            separator: Separator between chunks
            
        Returns:
            Formatted context string
        """
        try:
            formatted_parts = []
            
            for i, chunk in enumerate(chunks, 1):
                content = chunk["content"]
                
                if include_metadata:
                    metadata = chunk.get("metadata", {})
                    doc_id = metadata.get("document_id", "Unknown")
                    chunk_idx = metadata.get("chunk_index", "?")
                    
                    formatted = f"[Source {i} - Document {doc_id}, Chunk {chunk_idx}]\n{content}"
                else:
                    formatted = content
                
                formatted_parts.append(formatted)
            
            return separator.join(formatted_parts)
            
        except Exception as e:
            logger.error(f"Error formatting context: {str(e)}")
            return ""

    async def retrieve_for_documents(
        self,
        query: str,
        document_ids: List[UUID],
        top_k: int = 5
    ) -> Dict[UUID, List[Dict[str, Any]]]:
        """
        Retrieve chunks from specific documents.
        
        Args:
            query: Search query
            document_ids: List of document IDs to search in
            top_k: Results per document
            
        Returns:
            Dictionary mapping document IDs to their retrieved chunks
        """
        try:
            results_by_doc = {}
            
            for doc_id in document_ids:
                results = await self.vectorstore.search_by_document(
                    query=query,
                    document_id=doc_id,
                    top_k=top_k
                )
                if results:
                    results_by_doc[doc_id] = results
            
            return results_by_doc
            
        except Exception as e:
            logger.error(f"Error retrieving for documents: {str(e)}")
            return {}
