"""Document processing workflow using LangGraph."""

from typing import TypedDict, Annotated, Sequence, Optional
from langgraph.graph import Graph, StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
import operator

from ..services.llm_service import LLMService, DocumentClassificationOutput
from ..services.embedding_service import EmbeddingService
from ..rag.vectorstore import VectorStore
from ..core.logging import get_logger

logger = get_logger(__name__)


class DocumentProcessingState(TypedDict):
    """State for document processing workflow."""
    document_id: str
    document_text: str
    document_type: str
    classification: dict
    extracted_entities: dict
    chunks: list
    embeddings_created: bool
    indexed: bool
    error: Optional[str]
    messages: Annotated[Sequence[BaseMessage], operator.add]


class DocumentProcessingWorkflow:
    """
    LangGraph workflow for document processing.
    
    Pipeline stages:
    1. Classification
    2. Entity extraction
    3. Chunking
    4. Embedding generation
    5. Vector indexing
    """

    def __init__(
        self,
        llm_service: LLMService = None,
        embedding_service: EmbeddingService = None,
        vectorstore: VectorStore = None
    ):
        """Initialize workflow."""
        self.llm_service = llm_service or LLMService()
        self.embedding_service = embedding_service or EmbeddingService()
        self.vectorstore = vectorstore or VectorStore()
        
        # Build workflow graph
        self.workflow = self._build_workflow()
        logger.info("Initialized document processing workflow")

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(DocumentProcessingState)
        
        # Add nodes
        workflow.add_node("classify", self._classify_document)
        workflow.add_node("extract_entities", self._extract_entities)
        workflow.add_node("chunk_text", self._chunk_text)
        workflow.add_node("generate_embeddings", self._generate_embeddings)
        workflow.add_node("index_vectors", self._index_vectors)
        
        # Add edges (sequential pipeline)
        workflow.set_entry_point("classify")
        workflow.add_edge("classify", "extract_entities")
        workflow.add_edge("extract_entities", "chunk_text")
        workflow.add_edge("chunk_text", "generate_embeddings")
        workflow.add_edge("generate_embeddings", "index_vectors")
        workflow.add_edge("index_vectors", END)
        
        return workflow.compile()

    async def _classify_document(self, state: DocumentProcessingState) -> DocumentProcessingState:
        """Classify the document."""
        try:
            logger.info(f"Classifying document: {state['document_id']}")
            
            classification = await self.llm_service.classify_document(
                text=state["document_text"],
                metadata={"document_id": state["document_id"]}
            )
            
            state["classification"] = classification.model_dump()
            state["document_type"] = classification.document_type
            state["messages"].append(
                AIMessage(content=f"Classified as: {classification.document_type}")
            )
            
            logger.info(f"Classification complete: {classification.document_type}")
            
        except Exception as e:
            logger.error(f"Classification error: {str(e)}", exc_info=True)
            state["error"] = f"Classification failed: {str(e)}"
        
        return state

    async def _extract_entities(self, state: DocumentProcessingState) -> DocumentProcessingState:
        """Extract named entities."""
        try:
            logger.info(f"Extracting entities from document: {state['document_id']}")
            
            entities = await self.llm_service.extract_entities(
                text=state["document_text"]
            )
            
            state["extracted_entities"] = entities
            state["messages"].append(
                AIMessage(content=f"Extracted {len(entities)} entity types")
            )
            
            logger.info(f"Entity extraction complete: {list(entities.keys())}")
            
        except Exception as e:
            logger.error(f"Entity extraction error: {str(e)}", exc_info=True)
            state["error"] = f"Entity extraction failed: {str(e)}"
        
        return state

    async def _chunk_text(self, state: DocumentProcessingState) -> DocumentProcessingState:
        """Chunk the document text."""
        try:
            logger.info(f"Chunking document: {state['document_id']}")
            
            chunks = self.embedding_service.chunk_text(
                text=state["document_text"],
                metadata={
                    "document_id": state["document_id"],
                    "document_type": state.get("document_type")
                }
            )
            
            state["chunks"] = chunks
            state["messages"].append(
                AIMessage(content=f"Created {len(chunks)} chunks")
            )
            
            logger.info(f"Chunking complete: {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Chunking error: {str(e)}", exc_info=True)
            state["error"] = f"Chunking failed: {str(e)}"
        
        return state

    async def _generate_embeddings(self, state: DocumentProcessingState) -> DocumentProcessingState:
        """Generate embeddings for chunks."""
        try:
            logger.info(f"Generating embeddings for document: {state['document_id']}")
            
            chunk_texts = [chunk["content"] for chunk in state["chunks"]]
            embeddings = await self.embedding_service.embed_documents(chunk_texts)
            
            # Add embeddings to chunks
            for chunk, embedding in zip(state["chunks"], embeddings):
                chunk["embedding"] = embedding
            
            state["embeddings_created"] = True
            state["messages"].append(
                AIMessage(content=f"Generated {len(embeddings)} embeddings")
            )
            
            logger.info(f"Embedding generation complete")
            
        except Exception as e:
            logger.error(f"Embedding error: {str(e)}", exc_info=True)
            state["error"] = f"Embedding generation failed: {str(e)}"
        
        return state

    async def _index_vectors(self, state: DocumentProcessingState) -> DocumentProcessingState:
        """Index vectors in vector store."""
        try:
            logger.info(f"Indexing vectors for document: {state['document_id']}")
            
            chunk_ids = await self.vectorstore.add_documents(
                chunks=state["chunks"],
                document_id=state["document_id"]
            )
            
            state["indexed"] = True
            state["messages"].append(
                AIMessage(content=f"Indexed {len(chunk_ids)} vectors")
            )
            
            logger.info(f"Vector indexing complete")
            
        except Exception as e:
            logger.error(f"Indexing error: {str(e)}", exc_info=True)
            state["error"] = f"Vector indexing failed: {str(e)}"
        
        return state

    async def process_document(
        self,
        document_id: str,
        document_text: str
    ) -> dict:
        """
        Process a document through the workflow.
        
        Args:
            document_id: Document ID
            document_text: Document text content
            
        Returns:
            Final state dictionary
        """
        try:
            logger.info(f"Starting workflow for document: {document_id}")
            
            # Initialize state
            initial_state = DocumentProcessingState(
                document_id=document_id,
                document_text=document_text,
                document_type="unknown",
                classification={},
                extracted_entities={},
                chunks=[],
                embeddings_created=False,
                indexed=False,
                error=None,
                messages=[HumanMessage(content=f"Processing document {document_id}")]
            )
            
            # Run workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            logger.info(f"Workflow complete for document: {document_id}")
            return dict(final_state)
            
        except Exception as e:
            logger.error(f"Workflow error: {str(e)}", exc_info=True)
            return {
                "document_id": document_id,
                "error": str(e),
                "indexed": False
            }
