"""Celery workers for background tasks."""

from pathlib import Path
from uuid import UUID
from typing import Dict, Any
import asyncio

from .celery_app import celery_app
from ..core.logging import get_logger
from ..db.session import async_session_maker
from ..db.models import Document, ProcessingJob, DocumentStatus, ProcessingStage
from ..services import DocumentService, EmailService, LLMService, EmbeddingService
from ..agents import DocumentProcessingWorkflow
from ..rag import VectorStore

logger = get_logger(__name__)


def run_async(coro):
    """Helper to run async functions in Celery tasks."""
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(coro)


@celery_app.task(bind=True, name="process_document")
def process_document_task(self, document_id: str) -> Dict[str, Any]:
    """
    Process a document: extract text, classify, embed, and index.
    
    Args:
        document_id: Document ID to process
        
    Returns:
        Processing result dictionary
    """
    try:
        logger.info(f"Processing document: {document_id}")
        
        async def _process():
            async with async_session_maker() as db:
                # Get document
                doc_service = DocumentService(db)
                document = await doc_service.get_document(UUID(document_id))
                
                if not document:
                    raise ValueError(f"Document not found: {document_id}")
                
                # Update status
                await doc_service.update_document(
                    document.id,
                    {"status": DocumentStatus.PROCESSING}
                )
                
                # Extract text
                logger.info(f"Extracting text from {document.filename}")
                text = await doc_service.extract_text(document)
                
                if not text:
                    raise ValueError("No text extracted from document")
                
                # Run processing workflow
                workflow = DocumentProcessingWorkflow()
                result = await workflow.process_document(
                    document_id=str(document.id),
                    document_text=text
                )
                
                # Update document with results
                await doc_service.update_document(
                    document.id,
                    {
                        "status": DocumentStatus.COMPLETED if result.get("indexed") else DocumentStatus.FAILED,
                        "classification": result.get("classification"),
                        "metadata": {
                            **document.metadata,
                            "entities": result.get("extracted_entities", {}),
                            "chunk_count": len(result.get("chunks", []))
                        },
                        "error_message": result.get("error")
                    }
                )
                
                logger.info(f"Document processing complete: {document_id}")
                return {
                    "document_id": document_id,
                    "status": "completed" if result.get("indexed") else "failed",
                    "chunks_created": len(result.get("chunks", [])),
                    "classification": result.get("classification", {}).get("document_type"),
                }
        
        return run_async(_process())
        
    except Exception as e:
        logger.error(f"Error processing document {document_id}: {str(e)}", exc_info=True)
        
        # Update document status
        async def _mark_failed():
            async with async_session_maker() as db:
                doc_service = DocumentService(db)
                await doc_service.update_document(
                    UUID(document_id),
                    {
                        "status": DocumentStatus.FAILED,
                        "error_message": str(e)
                    }
                )
        
        run_async(_mark_failed())
        raise


@celery_app.task(bind=True, name="sync_emails")
def sync_emails_task(
    self,
    user_id: str,
    folder: str = "INBOX",
    limit: int = 100
) -> Dict[str, Any]:
    """
    Sync emails from IMAP server.
    
    Args:
        user_id: User ID
        folder: Email folder
        limit: Max emails to fetch
        
    Returns:
        Sync result dictionary
    """
    try:
        logger.info(f"Syncing emails for user: {user_id}")
        
        async def _sync():
            async with async_session_maker() as db:
                email_service = EmailService(db)
                result = await email_service.sync_emails(
                    user_id=UUID(user_id),
                    folder=folder,
                    limit=limit
                )
                return result
        
        return run_async(_sync())
        
    except Exception as e:
        logger.error(f"Error syncing emails: {str(e)}", exc_info=True)
        raise


@celery_app.task(bind=True, name="generate_document_embeddings")
def generate_document_embeddings_task(self, document_id: str) -> Dict[str, Any]:
    """
    Generate embeddings for a document.
    
    Args:
        document_id: Document ID
        
    Returns:
        Result dictionary
    """
    try:
        logger.info(f"Generating embeddings for document: {document_id}")
        
        async def _generate():
            async with async_session_maker() as db:
                doc_service = DocumentService(db)
                document = await doc_service.get_document(UUID(document_id))
                
                if not document:
                    raise ValueError(f"Document not found: {document_id}")
                
                # Get text
                text = document.extracted_text or document.ocr_text or ""
                if not text:
                    raise ValueError("No text available for embedding")
                
                # Generate embeddings
                embedding_service = EmbeddingService()
                chunks = await embedding_service.embed_chunks(
                    text=text,
                    metadata={"document_id": str(document.id)}
                )
                
                # Store chunks
                await doc_service.create_chunks(document, chunks)
                
                # Index in vector store
                vectorstore = VectorStore()
                await vectorstore.add_documents(chunks, document.id)
                
                logger.info(f"Generated {len(chunks)} embeddings for document: {document_id}")
                return {
                    "document_id": document_id,
                    "chunks_created": len(chunks),
                    "status": "success"
                }
        
        return run_async(_generate())
        
    except Exception as e:
        logger.error(f"Error generating embeddings: {str(e)}", exc_info=True)
        raise


@celery_app.task(bind=True, name="classify_document")
def classify_document_task(self, document_id: str) -> Dict[str, Any]:
    """
    Classify a document using LLM.
    
    Args:
        document_id: Document ID
        
    Returns:
        Classification result
    """
    try:
        logger.info(f"Classifying document: {document_id}")
        
        async def _classify():
            async with async_session_maker() as db:
                doc_service = DocumentService(db)
                document = await doc_service.get_document(UUID(document_id))
                
                if not document:
                    raise ValueError(f"Document not found: {document_id}")
                
                # Get text
                text = document.extracted_text or document.ocr_text or ""
                if not text:
                    raise ValueError("No text available for classification")
                
                # Classify
                llm_service = LLMService()
                classification = await llm_service.classify_document(text)
                
                # Update document
                await doc_service.update_document(
                    document.id,
                    {"classification": classification.model_dump()}
                )
                
                logger.info(f"Classification complete: {classification.document_type}")
                return classification.model_dump()
        
        return run_async(_classify())
        
    except Exception as e:
        logger.error(f"Error classifying document: {str(e)}", exc_info=True)
        raise


@celery_app.task(bind=True, name="batch_process_documents")
def batch_process_documents_task(self, document_ids: list) -> Dict[str, Any]:
    """
    Process multiple documents in batch.
    
    Args:
        document_ids: List of document IDs
        
    Returns:
        Batch processing result
    """
    try:
        logger.info(f"Batch processing {len(document_ids)} documents")
        
        # Queue individual tasks
        job_ids = []
        for doc_id in document_ids:
            task = process_document_task.delay(doc_id)
            job_ids.append(str(task.id))
        
        return {
            "total_documents": len(document_ids),
            "job_ids": job_ids,
            "status": "queued"
        }
        
    except Exception as e:
        logger.error(f"Error in batch processing: {str(e)}", exc_info=True)
        raise


# Periodic tasks
@celery_app.task(name="cleanup_old_jobs")
def cleanup_old_jobs_task() -> Dict[str, Any]:
    """
    Clean up old processing jobs (periodic task).
    
    Returns:
        Cleanup result
    """
    try:
        logger.info("Running cleanup task")
        
        async def _cleanup():
            from datetime import datetime, timedelta
            from sqlalchemy import delete
            
            async with async_session_maker() as db:
                # Delete jobs older than 30 days
                cutoff_date = datetime.utcnow() - timedelta(days=30)
                
                result = await db.execute(
                    delete(ProcessingJob).where(
                        ProcessingJob.created_at < cutoff_date
                    )
                )
                await db.commit()
                
                deleted_count = result.rowcount
                logger.info(f"Deleted {deleted_count} old processing jobs")
                return {"deleted_count": deleted_count}
        
        return run_async(_cleanup())
        
    except Exception as e:
        logger.error(f"Error in cleanup task: {str(e)}", exc_info=True)
        raise


# Configure periodic tasks
celery_app.conf.beat_schedule = {
    "cleanup-old-jobs-daily": {
        "task": "cleanup_old_jobs",
        "schedule": 86400.0,  # Daily
    },
}
