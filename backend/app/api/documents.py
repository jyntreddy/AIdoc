"""Document management endpoints."""

from typing import Annotated, List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.dependencies import get_current_active_user
from ..db.session import get_db
from ..db.models import User
from ..schemas.document import DocumentResponse, DocumentCreate, DocumentUpdate
from ..services.document_service import DocumentService
from ..tasks.workers import process_document_task

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """
    Upload a new document.
    
    Args:
        file: Uploaded file
        db: Database session
        current_user: Current user
        
    Returns:
        Created document
    """
    import os
    from pathlib import Path
    from ..core.config import settings
    
    # Save file
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / f"{current_user.id}_{file.filename}"
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Create document record
    doc_service = DocumentService(db)
    document = await doc_service.create_document(
        filename=file.filename,
        file_path=str(file_path),
        content_type=file.content_type,
        user_id=current_user.id,
        metadata={"original_filename": file.filename}
    )
    
    # Queue processing task
    process_document_task.delay(str(document.id))
    
    return document


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
) -> List[dict]:
    """
    List user's documents.
    
    Args:
        db: Database session
        current_user: Current user
        skip: Number of records to skip
        limit: Max records to return
        
    Returns:
        List of documents
    """
    from sqlalchemy import select
    from ..db.models import Document
    
    result = await db.execute(
        select(Document)
        .where(Document.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(Document.created_at.desc())
    )
    
    return result.scalars().all()


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """
    Get a document by ID.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current user
        
    Returns:
        Document details
    """
    doc_service = DocumentService(db)
    document = await doc_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check ownership
    if document.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this document"
        )
    
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a document.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current user
    """
    doc_service = DocumentService(db)
    document = await doc_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if document.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this document"
        )
    
    # Delete from vector store
    from ..rag import VectorStore
    vectorstore = VectorStore()
    await vectorstore.delete_document(document_id)
    
    # Delete from database
    await db.delete(document)
    await db.commit()


@router.post("/{document_id}/reprocess", response_model=dict)
async def reprocess_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """
    Reprocess a document.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current user
        
    Returns:
        Task information
    """
    doc_service = DocumentService(db)
    document = await doc_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if document.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to reprocess this document"
        )
    
    # Queue processing task
    task = process_document_task.delay(str(document_id))
    
    return {
        "task_id": str(task.id),
        "document_id": str(document_id),
        "status": "queued"
    }


@router.get("/{document_id}/chunks", response_model=List[dict])
async def get_document_chunks(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> List[dict]:
    """
    Get document chunks.
    
    Args:
        document_id: Document ID
        db: Database session
        current_user: Current user
        
    Returns:
        List of chunks
    """
    from sqlalchemy import select
    from ..db.models import Document, Chunk
    
    # Check document exists and user has access
    document = await db.get(Document, document_id)
    if not document or document.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Get chunks
    result = await db.execute(
        select(Chunk)
        .where(Chunk.document_id == document_id)
        .order_by(Chunk.chunk_index)
    )
    
    chunks = result.scalars().all()
    
    return [
        {
            "id": str(chunk.id),
            "content": chunk.content,
            "chunk_index": chunk.chunk_index,
            "metadata": chunk.metadata
        }
        for chunk in chunks
    ]
