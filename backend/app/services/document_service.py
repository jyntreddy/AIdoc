"""Document processing service."""

from pathlib import Path
from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import aiofiles

from ..db.models import Document, DocumentStatus, DocumentType, Chunk
from ..schemas.document import DocumentCreate, DocumentUpdate
from ..utils import PDFExtractor, OCRProcessor
from ..core.logging import get_logger
from ..core.config import settings

logger = get_logger(__name__)


class DocumentService:
    """
    Service for document processing operations.
    
    Handles:
    - Document CRUD operations
    - Text extraction (PDF, images)
    - OCR processing
    - Chunk generation
    """

    def __init__(self, db: AsyncSession):
        """Initialize document service."""
        self.db = db
        self.pdf_extractor = PDFExtractor()
        self.ocr_processor = OCRProcessor()

    async def create_document(
        self,
        document_data: DocumentCreate,
        owner_id: UUID
    ) -> Document:
        """
        Create a new document in database.
        
        Args:
            document_data: Document creation data
            owner_id: ID of document owner
            
        Returns:
            Created document
        """
        try:
            document = Document(
                filename=document_data.filename,
                original_filename=document_data.original_filename,
                file_path=document_data.file_path,
                file_size=document_data.file_size,
                mime_type=document_data.mime_type,
                document_type=document_data.document_type,
                metadata=document_data.metadata,
                owner_id=owner_id,
                status=DocumentStatus.PENDING
            )
            
            self.db.add(document)
            await self.db.commit()
            await self.db.refresh(document)
            
            logger.info(f"Created document: {document.id}")
            return document
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error creating document: {str(e)}", exc_info=True)
            raise

    async def get_document(self, document_id: UUID) -> Optional[Document]:
        """Get document by ID."""
        try:
            result = await self.db.execute(
                select(Document).where(Document.id == document_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting document: {str(e)}")
            return None

    async def update_document(
        self,
        document_id: UUID,
        updates: DocumentUpdate
    ) -> Optional[Document]:
        """Update document."""
        try:
            document = await self.get_document(document_id)
            if not document:
                return None
            
            update_data = updates.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(document, field, value)
            
            await self.db.commit()
            await self.db.refresh(document)
            
            logger.info(f"Updated document: {document_id}")
            return document
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error updating document: {str(e)}", exc_info=True)
            raise

    async def extract_text(self, document: Document) -> str:
        """
        Extract text from document based on type.
        
        Args:
            document: Document to process
            
        Returns:
            Extracted text
        """
        try:
            file_path = Path(document.file_path)
            
            if document.document_type == DocumentType.PDF:
                # Check if scanned
                is_scanned = self.pdf_extractor.is_scanned_pdf(file_path)
                
                if is_scanned:
                    logger.info(f"Processing scanned PDF: {document.id}")
                    # Extract images and OCR
                    images_dir = Path(settings.PROCESSED_DIR) / str(document.id) / "images"
                    image_paths = self.pdf_extractor.extract_images(file_path, images_dir)
                    text = self.ocr_processor.process_scanned_pdf_images(image_paths)
                    
                    # Update document with OCR text
                    await self.update_document(
                        document.id,
                        DocumentUpdate(ocr_text=text)
                    )
                else:
                    logger.info(f"Processing text PDF: {document.id}")
                    text = self.pdf_extractor.extract_text(file_path)
                    
                    # Update document with extracted text
                    await self.update_document(
                        document.id,
                        DocumentUpdate(extracted_text=text)
                    )
                
                return text
                
            elif document.document_type == DocumentType.IMAGE:
                logger.info(f"Processing image: {document.id}")
                text = self.ocr_processor.extract_text(file_path)
                
                # Update document with OCR text
                await self.update_document(
                    document.id,
                    DocumentUpdate(ocr_text=text)
                )
                
                return text
                
            elif document.document_type == DocumentType.TEXT:
                logger.info(f"Reading text file: {document.id}")
                async with aiofiles.open(file_path, mode='r', encoding='utf-8') as f:
                    text = await f.read()
                
                # Update document with text
                await self.update_document(
                    document.id,
                    DocumentUpdate(extracted_text=text)
                )
                
                return text
                
            else:
                logger.warning(f"Unsupported document type: {document.document_type}")
                return ""
                
        except Exception as e:
            logger.error(f"Error extracting text from document {document.id}: {str(e)}", exc_info=True)
            raise

    async def create_chunks(
        self,
        document: Document,
        chunks_data: List[dict]
    ) -> List[Chunk]:
        """
        Create text chunks for a document.
        
        Args:
            document: Document to chunk
            chunks_data: List of chunk dictionaries with content and metadata
            
        Returns:
            List of created chunks
        """
        try:
            chunks = []
            
            for chunk_data in chunks_data:
                chunk = Chunk(
                    document_id=document.id,
                    chunk_index=chunk_data["metadata"]["chunk_index"],
                    content=chunk_data["content"],
                    metadata=chunk_data["metadata"]
                )
                chunks.append(chunk)
            
            self.db.add_all(chunks)
            await self.db.commit()
            
            logger.info(f"Created {len(chunks)} chunks for document {document.id}")
            return chunks
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error creating chunks: {str(e)}", exc_info=True)
            raise

    async def get_document_chunks(self, document_id: UUID) -> List[Chunk]:
        """Get all chunks for a document."""
        try:
            result = await self.db.execute(
                select(Chunk)
                .where(Chunk.document_id == document_id)
                .order_by(Chunk.chunk_index)
            )
            return list(result.scalars().all())
        except Exception as e:
            logger.error(f"Error getting chunks: {str(e)}")
            return []

    async def delete_document(self, document_id: UUID) -> bool:
        """Delete a document and its associated data."""
        try:
            document = await self.get_document(document_id)
            if not document:
                return False
            
            # Delete file
            try:
                file_path = Path(document.file_path)
                if file_path.exists():
                    file_path.unlink()
            except Exception as e:
                logger.warning(f"Failed to delete file: {str(e)}")
            
            # Delete from database (cascades to chunks, etc.)
            await self.db.delete(document)
            await self.db.commit()
            
            logger.info(f"Deleted document: {document_id}")
            return True
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error deleting document: {str(e)}", exc_info=True)
            return False

    async def list_documents(
        self,
        owner_id: UUID,
        skip: int = 0,
        limit: int = 100,
        status: Optional[DocumentStatus] = None
    ) -> tuple[List[Document], int]:
        """
        List documents with pagination.
        
        Returns:
            Tuple of (documents, total_count)
        """
        try:
            # Build query
            query = select(Document).where(Document.owner_id == owner_id)
            
            if status:
                query = query.where(Document.status == status)
            
            # Get total count
            count_result = await self.db.execute(
                select(func.count()).select_from(query.subquery())
            )
            total = count_result.scalar_one()
            
            # Get paginated results
            query = query.order_by(Document.created_at.desc()).offset(skip).limit(limit)
            result = await self.db.execute(query)
            documents = list(result.scalars().all())
            
            return documents, total
            
        except Exception as e:
            logger.error(f"Error listing documents: {str(e)}")
            return [], 0
