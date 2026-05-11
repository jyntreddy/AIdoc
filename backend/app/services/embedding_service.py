"""Embedding service for vector representations."""

from typing import List, Optional
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
import numpy as np

from ..core.config import settings
from ..core.logging import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    """
    Service for generating text embeddings.
    
    Features:
    - Generate embeddings using OpenAI
    - Batch embedding generation
    - Text chunking for long documents
    - Similarity computation
    """

    def __init__(
        self,
        model: str = None,
        chunk_size: int = None,
        chunk_overlap: int = None
    ):
        """
        Initialize embedding service.
        
        Args:
            model: Embedding model name
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.model = model or settings.OPENAI_EMBEDDING_MODEL
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        
        self.embeddings = OpenAIEmbeddings(
            model=self.model,
            api_key=settings.OPENAI_API_KEY,
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        logger.info(f"Initialized embedding service with model: {self.model}")

    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector as list of floats
        """
        try:
            embedding = await self.embeddings.aembed_query(text)
            logger.debug(f"Generated embedding of dimension: {len(embedding)}")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}", exc_info=True)
            raise

    async def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of embedding vectors
        """
        try:
            embeddings = await self.embeddings.aembed_documents(texts)
            logger.info(f"Generated {len(embeddings)} embeddings")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}", exc_info=True)
            raise

    def chunk_text(
        self,
        text: str,
        metadata: Optional[dict] = None
    ) -> List[dict]:
        """
        Split text into chunks with metadata.
        
        Args:
            text: Input text
            metadata: Optional metadata to include with each chunk
            
        Returns:
            List of dictionaries with 'content' and 'metadata'
        """
        try:
            # Split text
            chunks = self.text_splitter.split_text(text)
            
            # Create chunk dictionaries
            chunk_dicts = []
            for i, chunk in enumerate(chunks):
                chunk_dict = {
                    "content": chunk,
                    "metadata": {
                        **(metadata or {}),
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                    }
                }
                chunk_dicts.append(chunk_dict)
            
            logger.info(f"Split text into {len(chunk_dicts)} chunks")
            return chunk_dicts
            
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}", exc_info=True)
            raise

    async def embed_chunks(
        self,
        text: str,
        metadata: Optional[dict] = None
    ) -> List[dict]:
        """
        Chunk text and generate embeddings for each chunk.
        
        Args:
            text: Input text
            metadata: Optional metadata
            
        Returns:
            List of chunk dictionaries with embeddings
        """
        try:
            # Chunk text
            chunks = self.chunk_text(text, metadata)
            
            # Extract content
            chunk_texts = [chunk["content"] for chunk in chunks]
            
            # Generate embeddings
            embeddings = await self.embed_documents(chunk_texts)
            
            # Combine chunks with embeddings
            for chunk, embedding in zip(chunks, embeddings):
                chunk["embedding"] = embedding
            
            logger.info(f"Generated embeddings for {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error embedding chunks: {str(e)}", exc_info=True)
            raise

    def compute_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float]
    ) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Cosine similarity score (0-1)
        """
        try:
            # Convert to numpy arrays
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # Compute cosine similarity
            similarity = np.dot(vec1, vec2) / (
                np.linalg.norm(vec1) * np.linalg.norm(vec2)
            )
            
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error computing similarity: {str(e)}")
            return 0.0

    async def find_most_similar(
        self,
        query: str,
        candidates: List[str],
        top_k: int = 5
    ) -> List[tuple]:
        """
        Find most similar texts to a query.
        
        Args:
            query: Query text
            candidates: List of candidate texts
            top_k: Number of top results to return
            
        Returns:
            List of (index, similarity_score) tuples
        """
        try:
            # Generate embeddings
            query_embedding = await self.embed_text(query)
            candidate_embeddings = await self.embed_documents(candidates)
            
            # Compute similarities
            similarities = []
            for i, candidate_embedding in enumerate(candidate_embeddings):
                similarity = self.compute_similarity(query_embedding, candidate_embedding)
                similarities.append((i, similarity))
            
            # Sort by similarity
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            # Return top k
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Error finding similar texts: {str(e)}", exc_info=True)
            return []

    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by the model.
        
        Returns:
            Embedding dimension
        """
        # OpenAI embedding dimensions
        dimensions = {
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "text-embedding-ada-002": 1536,
        }
        return dimensions.get(self.model, 1536)
