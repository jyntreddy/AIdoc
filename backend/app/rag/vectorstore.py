"""Vector store management using ChromaDB."""

from typing import List, Dict, Any, Optional
from uuid import UUID
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

from ..core.config import settings
from ..core.logging import get_logger

logger = get_logger(__name__)


class VectorStore:
    """
    Vector store for document embeddings using ChromaDB.
    
    Features:
    - Document indexing
    - Semantic search
    - Metadata filtering
    - Batch operations
    """

    def __init__(
        self,
        collection_name: str = None,
        persist_directory: str = None
    ):
        """
        Initialize vector store.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist data
        """
        self.collection_name = collection_name or settings.CHROMA_COLLECTION_NAME
        self.persist_directory = persist_directory or settings.CHROMA_PERSIST_DIRECTORY
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize LangChain wrapper
        self.vectorstore = Chroma(
            client=self.client,
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )
        
        logger.info(f"Initialized vector store: {self.collection_name}")

    async def add_documents(
        self,
        chunks: List[Dict[str, Any]],
        document_id: UUID
    ) -> List[str]:
        """
        Add document chunks to vector store.
        
        Args:
            chunks: List of chunk dictionaries with content, embedding, metadata
            document_id: Document ID
            
        Returns:
            List of chunk IDs
        """
        try:
            texts = []
            metadatas = []
            ids = []
            
            for chunk in chunks:
                chunk_id = str(chunk.get("id") or chunk.get("chunk_id"))
                
                texts.append(chunk["content"])
                metadatas.append({
                    "document_id": str(document_id),
                    "chunk_index": chunk["metadata"]["chunk_index"],
                    **chunk["metadata"]
                })
                ids.append(chunk_id)
            
            # Add to vector store
            self.vectorstore.add_texts(
                texts=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(chunks)} chunks to vector store for document {document_id}")
            return ids
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {str(e)}", exc_info=True)
            raise

    async def search(
        self,
        query: str,
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Semantic search in vector store.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter: Metadata filter
            
        Returns:
            List of search results with content, metadata, and scores
        """
        try:
            # Perform similarity search with scores
            results = self.vectorstore.similarity_search_with_score(
                query=query,
                k=top_k,
                filter=filter
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": float(score),
                    "document_id": doc.metadata.get("document_id"),
                    "chunk_index": doc.metadata.get("chunk_index")
                })
            
            logger.info(f"Found {len(formatted_results)} results for query")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {str(e)}", exc_info=True)
            return []

    async def search_by_document(
        self,
        query: str,
        document_id: UUID,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search within a specific document.
        
        Args:
            query: Search query
            document_id: Document ID to search in
            top_k: Number of results
            
        Returns:
            List of search results
        """
        return await self.search(
            query=query,
            top_k=top_k,
            filter={"document_id": str(document_id)}
        )

    async def delete_document(self, document_id: UUID) -> bool:
        """
        Delete all chunks for a document.
        
        Args:
            document_id: Document ID
            
        Returns:
            True if successful
        """
        try:
            # Get all chunks for document
            results = self.collection.get(
                where={"document_id": str(document_id)}
            )
            
            if results["ids"]:
                # Delete chunks
                self.collection.delete(ids=results["ids"])
                logger.info(f"Deleted {len(results['ids'])} chunks for document {document_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document from vector store: {str(e)}", exc_info=True)
            return False

    async def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific chunk by ID."""
        try:
            result = self.collection.get(ids=[chunk_id])
            
            if result["ids"]:
                return {
                    "id": result["ids"][0],
                    "content": result["documents"][0],
                    "metadata": result["metadatas"][0]
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting chunk: {str(e)}")
            return None

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            count = self.collection.count()
            
            return {
                "collection_name": self.collection_name,
                "total_chunks": count,
                "persist_directory": self.persist_directory
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {}

    async def clear_collection(self) -> bool:
        """Clear all data from collection (use with caution)."""
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            logger.warning(f"Cleared collection: {self.collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False
