"""Email processing service."""

from typing import List, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pathlib import Path

from ..db.models import Email, Document, DocumentType, DocumentStatus
from ..schemas.email import EmailCreate
from ..schemas.document import DocumentCreate
from ..utils import EmailClient
from ..core.logging import get_logger
from ..core.config import settings

logger = get_logger(__name__)


class EmailService:
    """
    Service for email processing operations.
    
    Handles:
    - Email fetching from IMAP
    - Email storage
    - Attachment processing
    - Email-to-document conversion
    """

    def __init__(self, db: AsyncSession):
        """Initialize email service."""
        self.db = db

    async def sync_emails(
        self,
        user_id: UUID,
        folder: str = "INBOX",
        limit: int = 100,
        unseen_only: bool = True,
        since_date: Optional[datetime] = None
    ) -> dict:
        """
        Sync emails from IMAP server.
        
        Args:
            user_id: User ID for ownership
            folder: Email folder to sync
            limit: Maximum emails to fetch
            unseen_only: Only fetch unread emails
            since_date: Only fetch since this date
            
        Returns:
            Dictionary with sync statistics
        """
        try:
            # Initialize email client
            email_client = EmailClient()
            
            # Fetch emails
            emails = await email_client.fetch_emails_async(
                folder=folder,
                limit=limit,
                unseen_only=unseen_only,
                since_date=since_date
            )
            
            processed_count = 0
            failed_count = 0
            created_emails = []
            
            for email_data in emails:
                try:
                    # Create email and document
                    email_obj = await self._process_email(email_data, user_id)
                    if email_obj:
                        created_emails.append(email_obj)
                        processed_count += 1
                except Exception as e:
                    logger.error(f"Failed to process email: {str(e)}")
                    failed_count += 1
            
            logger.info(f"Synced {processed_count} emails, {failed_count} failed")
            
            return {
                "total_fetched": len(emails),
                "total_processed": processed_count,
                "total_failed": failed_count,
                "emails": created_emails
            }
            
        except Exception as e:
            logger.error(f"Error syncing emails: {str(e)}", exc_info=True)
            raise

    async def _process_email(
        self,
        email_data: dict,
        user_id: UUID
    ) -> Optional[Email]:
        """
        Process a single email into database.
        
        Args:
            email_data: Email data dictionary
            user_id: Owner user ID
            
        Returns:
            Created Email object or None
        """
        try:
            # Check if email already exists
            existing = await self.db.execute(
                select(Email).where(Email.message_id == email_data["message_id"])
            )
            if existing.scalar_one_or_none():
                logger.info(f"Email already exists: {email_data['message_id']}")
                return None
            
            # Create document for email
            email_dir = Path(settings.UPLOAD_DIR) / "emails"
            email_dir.mkdir(parents=True, exist_ok=True)
            
            # Save email body to file
            email_filename = f"email_{email_data['message_id'].replace('<', '').replace('>', '').replace('@', '_')}.txt"
            email_path = email_dir / email_filename
            
            email_content = email_data.get("body_text") or email_data.get("body_html") or ""
            with open(email_path, "w", encoding="utf-8") as f:
                f.write(f"Subject: {email_data.get('subject', 'No Subject')}\n")
                f.write(f"From: {email_data.get('sender')}\n")
                f.write(f"To: {', '.join(email_data.get('recipients', []))}\n")
                f.write(f"Date: {email_data.get('email_date')}\n\n")
                f.write(email_content)
            
            # Create Document
            document = Document(
                filename=email_filename,
                original_filename=email_filename,
                file_path=str(email_path),
                file_size=email_path.stat().st_size,
                mime_type="message/rfc822",
                document_type=DocumentType.EMAIL,
                extracted_text=email_content,
                metadata={
                    "subject": email_data.get("subject"),
                    "sender": email_data.get("sender"),
                    "recipients": email_data.get("recipients", []),
                    "has_attachments": email_data.get("has_attachments", False),
                },
                owner_id=user_id,
                status=DocumentStatus.COMPLETED
            )
            
            self.db.add(document)
            await self.db.flush()  # Get document ID
            
            # Create Email
            email = Email(
                document_id=document.id,
                message_id=email_data["message_id"],
                subject=email_data.get("subject"),
                sender=email_data["sender"],
                recipients=email_data.get("recipients", []),
                cc=email_data.get("cc"),
                bcc=email_data.get("bcc"),
                email_date=email_data.get("email_date"),
                has_attachments=email_data.get("has_attachments", False),
                attachment_count=email_data.get("attachment_count", 0),
                raw_headers=email_data.get("raw_headers"),
                body_html=email_data.get("body_html"),
                body_text=email_data.get("body_text")
            )
            
            self.db.add(email)
            await self.db.commit()
            await self.db.refresh(email)
            
            logger.info(f"Created email: {email.id}")
            return email
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error processing email: {str(e)}", exc_info=True)
            return None

    async def get_email(self, email_id: UUID) -> Optional[Email]:
        """Get email by ID."""
        try:
            result = await self.db.execute(
                select(Email).where(Email.id == email_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting email: {str(e)}")
            return None

    async def get_email_by_message_id(self, message_id: str) -> Optional[Email]:
        """Get email by message ID."""
        try:
            result = await self.db.execute(
                select(Email).where(Email.message_id == message_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting email: {str(e)}")
            return None

    async def list_emails(
        self,
        skip: int = 0,
        limit: int = 100,
        sender: Optional[str] = None
    ) -> tuple[List[Email], int]:
        """
        List emails with pagination.
        
        Returns:
            Tuple of (emails, total_count)
        """
        try:
            # Build query
            query = select(Email)
            
            if sender:
                query = query.where(Email.sender.contains(sender))
            
            # Get total count
            count_result = await self.db.execute(
                select(func.count()).select_from(query.subquery())
            )
            total = count_result.scalar_one()
            
            # Get paginated results
            query = query.order_by(Email.email_date.desc()).offset(skip).limit(limit)
            result = await self.db.execute(query)
            emails = list(result.scalars().all())
            
            return emails, total
            
        except Exception as e:
            logger.error(f"Error listing emails: {str(e)}")
            return [], 0

    async def search_emails(
        self,
        query: str,
        limit: int = 50
    ) -> List[Email]:
        """
        Search emails by subject or sender.
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching emails
        """
        try:
            result = await self.db.execute(
                select(Email)
                .where(
                    (Email.subject.ilike(f"%{query}%")) |
                    (Email.sender.ilike(f"%{query}%"))
                )
                .order_by(Email.email_date.desc())
                .limit(limit)
            )
            return list(result.scalars().all())
        except Exception as e:
            logger.error(f"Error searching emails: {str(e)}")
            return []
