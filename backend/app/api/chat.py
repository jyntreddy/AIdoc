"""RAG and chat endpoints."""

from typing import Annotated, List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.dependencies import get_current_active_user
from ..db.session import get_db
from ..db.models import User, ChatSession, ChatMessage
from ..schemas.rag import RAGQuery, RAGResponse
from ..schemas.chat import ChatSessionCreate, ChatSessionResponse, ChatMessageResponse
from ..rag import RAGPipeline
from sqlalchemy import select

router = APIRouter(prefix="/rag", tags=["rag", "chat"])


@router.post("/query", response_model=RAGResponse)
async def query_rag(
    query: RAGQuery,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> dict:
    """
    Query the RAG system.
    
    Args:
        query: RAG query parameters
        db: Database session
        current_user: Current user
        
    Returns:
        RAG response with answer and sources
    """
    pipeline = RAGPipeline()
    
    # Build filter for user's documents
    filter_dict = {"user_id": str(current_user.id)}
    if query.document_ids:
        filter_dict["document_id"] = {"$in": [str(doc_id) for doc_id in query.document_ids]}
    
    result = await pipeline.query(
        question=query.question,
        top_k=query.top_k,
        filter=filter_dict,
        conversation_history=query.conversation_history,
        include_sources=True
    )
    
    return RAGResponse(**result)


@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_chat_session(
    session_data: ChatSessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> ChatSession:
    """
    Create a new chat session.
    
    Args:
        session_data: Chat session data
        db: Database session
        current_user: Current user
        
    Returns:
        Created chat session
    """
    session = ChatSession(
        user_id=current_user.id,
        title=session_data.title,
        metadata=session_data.metadata or {}
    )
    
    db.add(session)
    await db.commit()
    await db.refresh(session)
    
    return session


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_chat_sessions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
) -> List[ChatSession]:
    """
    List user's chat sessions.
    
    Args:
        db: Database session
        current_user: Current user
        skip: Skip count
        limit: Limit count
        
    Returns:
        List of chat sessions
    """
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(ChatSession.updated_at.desc())
    )
    
    return result.scalars().all()


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> ChatSession:
    """
    Get a chat session by ID.
    
    Args:
        session_id: Session ID
        db: Database session
        current_user: Current user
        
    Returns:
        Chat session
    """
    session = await db.get(ChatSession, session_id)
    
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    return session


@router.post("/sessions/{session_id}/messages", response_model=ChatMessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    session_id: UUID,
    query: RAGQuery,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> ChatMessage:
    """
    Send a message in a chat session.
    
    Args:
        session_id: Session ID
        query: Message query
        db: Database session
        current_user: Current user
        
    Returns:
        Chat message with response
    """
    # Get session
    session = await db.get(ChatSession, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Get conversation history
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
        .limit(10)  # Last 10 messages
    )
    messages = result.scalars().all()
    
    conversation_history = [
        {"role": msg.role, "content": msg.content}
        for msg in messages
    ]
    
    # Query RAG
    pipeline = RAGPipeline()
    filter_dict = {"user_id": str(current_user.id)}
    if query.document_ids:
        filter_dict["document_id"] = {"$in": [str(doc_id) for doc_id in query.document_ids]}
    
    rag_result = await pipeline.query(
        question=query.question,
        top_k=query.top_k,
        filter=filter_dict,
        conversation_history=conversation_history,
        include_sources=True
    )
    
    # Save user message
    user_message = ChatMessage(
        session_id=session_id,
        role="user",
        content=query.question
    )
    db.add(user_message)
    
    # Save assistant message
    assistant_message = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=rag_result["answer"],
        metadata={
            "sources": rag_result.get("sources", []),
            "confidence": rag_result.get("confidence", 0.0)
        }
    )
    db.add(assistant_message)
    
    await db.commit()
    await db.refresh(assistant_message)
    
    return assistant_message


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_session_messages(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
) -> List[ChatMessage]:
    """
    Get messages from a chat session.
    
    Args:
        session_id: Session ID
        db: Database session
        current_user: Current user
        skip: Skip count
        limit: Limit count
        
    Returns:
        List of chat messages
    """
    # Check session access
    session = await db.get(ChatSession, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Get messages
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .offset(skip)
        .limit(limit)
        .order_by(ChatMessage.created_at)
    )
    
    return result.scalars().all()


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a chat session.
    
    Args:
        session_id: Session ID
        db: Database session
        current_user: Current user
    """
    session = await db.get(ChatSession, session_id)
    
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    await db.delete(session)
    await db.commit()
