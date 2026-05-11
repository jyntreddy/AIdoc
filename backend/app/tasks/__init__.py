"""Task modules for background processing."""

from .celery_app import celery_app
from .workers import (
    process_document_task,
    sync_emails_task,
    generate_document_embeddings_task,
    classify_document_task,
    batch_process_documents_task,
)

__all__ = [
    "celery_app",
    "process_document_task",
    "sync_emails_task",
    "generate_document_embeddings_task",
    "classify_document_task",
    "batch_process_documents_task",
]
