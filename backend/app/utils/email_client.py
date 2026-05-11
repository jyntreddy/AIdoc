"""Utilities for email processing and IMAP integration."""

import imaplib
import email
from email.header import decode_header
from email.utils import parsedate_to_datetime
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..core.config import settings
from ..core.logging import get_logger

logger = get_logger(__name__)


class EmailClient:
    """
    Gmail IMAP client for fetching emails and attachments.
    
    This client handles:
    - IMAP connection management
    - Email fetching with filters
    - Attachment extraction
    - Email parsing and metadata extraction
    """

    def __init__(
        self,
        server: str = None,
        port: int = None,
        email_address: str = None,
        password: str = None,
        use_ssl: bool = True
    ):
        """
        Initialize email client.
        
        Args:
            server: IMAP server address
            port: IMAP server port
            email_address: Email address for authentication
            password: Password or app-specific password
            use_ssl: Whether to use SSL
        """
        self.server = server or settings.IMAP_SERVER
        self.port = port or settings.IMAP_PORT
        self.email_address = email_address or settings.IMAP_EMAIL
        self.password = password or settings.IMAP_PASSWORD
        self.use_ssl = use_ssl or settings.IMAP_USE_SSL
        self.connection: Optional[imaplib.IMAP4_SSL] = None
        self._executor = ThreadPoolExecutor(max_workers=4)

    def connect(self) -> None:
        """Establish IMAP connection."""
        try:
            if self.use_ssl:
                self.connection = imaplib.IMAP4_SSL(self.server, self.port)
            else:
                self.connection = imaplib.IMAP4(self.server, self.port)
            
            self.connection.login(self.email_address, self.password)
            logger.info(f"Successfully connected to {self.server}")
        except Exception as e:
            logger.error(f"Failed to connect to IMAP server: {str(e)}", exc_info=True)
            raise

    def disconnect(self) -> None:
        """Close IMAP connection."""
        if self.connection:
            try:
                self.connection.logout()
                logger.info("Disconnected from IMAP server")
            except Exception as e:
                logger.error(f"Error disconnecting: {str(e)}")

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

    def list_folders(self) -> List[str]:
        """
        List all available folders.
        
        Returns:
            List of folder names
        """
        _, folders = self.connection.list()
        folder_names = []
        
        for folder in folders:
            # Parse folder name from IMAP LIST response
            parts = folder.decode().split(' "/" ')
            if len(parts) > 1:
                folder_name = parts[1].strip('"')
                folder_names.append(folder_name)
        
        return folder_names

    def fetch_emails(
        self,
        folder: str = "INBOX",
        limit: int = 100,
        unseen_only: bool = True,
        since_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch emails from specified folder.
        
        Args:
            folder: Folder to fetch from (default: INBOX)
            limit: Maximum number of emails to fetch
            unseen_only: Only fetch unread emails
            since_date: Only fetch emails since this date
            
        Returns:
            List of email dictionaries with metadata
        """
        try:
            # Select folder
            self.connection.select(folder, readonly=False)
            
            # Build search criteria
            search_criteria = []
            if unseen_only:
                search_criteria.append("UNSEEN")
            if since_date:
                date_str = since_date.strftime("%d-%b-%Y")
                search_criteria.append(f'SINCE {date_str}')
            
            search_query = " ".join(search_criteria) if search_criteria else "ALL"
            
            # Search for emails
            _, message_numbers = self.connection.search(None, search_query)
            email_ids = message_numbers[0].split()
            
            # Limit results
            email_ids = email_ids[-limit:] if len(email_ids) > limit else email_ids
            
            logger.info(f"Found {len(email_ids)} emails in {folder}")
            
            # Fetch emails
            emails = []
            for email_id in email_ids:
                try:
                    email_data = self._fetch_email(email_id)
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.error(f"Error fetching email {email_id}: {str(e)}")
            
            return emails
            
        except Exception as e:
            logger.error(f"Error fetching emails: {str(e)}", exc_info=True)
            raise

    def _fetch_email(self, email_id: bytes) -> Optional[Dict[str, Any]]:
        """
        Fetch and parse a single email.
        
        Args:
            email_id: Email ID from IMAP
            
        Returns:
            Email data dictionary
        """
        try:
            # Fetch email data
            _, msg_data = self.connection.fetch(email_id, "(RFC822)")
            email_body = msg_data[0][1]
            message = email.message_from_bytes(email_body)
            
            # Extract headers
            subject = self._decode_header(message.get("Subject", ""))
            sender = self._decode_header(message.get("From", ""))
            to = self._decode_header(message.get("To", ""))
            cc = self._decode_header(message.get("Cc", ""))
            date = message.get("Date")
            message_id = message.get("Message-ID", "")
            
            # Parse date
            email_date = None
            if date:
                try:
                    email_date = parsedate_to_datetime(date)
                except Exception as e:
                    logger.warning(f"Failed to parse date: {date}")
            
            # Extract body
            body_text, body_html = self._extract_body(message)
            
            # Extract attachments info
            attachments = self._get_attachments_info(message)
            
            return {
                "message_id": message_id,
                "subject": subject,
                "sender": sender,
                "recipients": [to] if to else [],
                "cc": [cc] if cc else None,
                "email_date": email_date,
                "body_text": body_text,
                "body_html": body_html,
                "has_attachments": len(attachments) > 0,
                "attachment_count": len(attachments),
                "attachments": attachments,
                "raw_headers": dict(message.items()),
                "imap_id": email_id.decode(),
            }
            
        except Exception as e:
            logger.error(f"Error parsing email: {str(e)}", exc_info=True)
            return None

    def _decode_header(self, header: str) -> str:
        """Decode email header."""
        if not header:
            return ""
        
        decoded_parts = []
        for part, encoding in decode_header(header):
            if isinstance(part, bytes):
                decoded_parts.append(
                    part.decode(encoding or "utf-8", errors="ignore")
                )
            else:
                decoded_parts.append(str(part))
        
        return "".join(decoded_parts)

    def _extract_body(self, message: email.message.Message) -> Tuple[str, str]:
        """
        Extract text and HTML body from email.
        
        Returns:
            Tuple of (text_body, html_body)
        """
        body_text = ""
        body_html = ""
        
        if message.is_multipart():
            for part in message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # Skip attachments
                if "attachment" in content_disposition:
                    continue
                
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or "utf-8"
                        decoded = payload.decode(charset, errors="ignore")
                        
                        if content_type == "text/plain":
                            body_text += decoded
                        elif content_type == "text/html":
                            body_html += decoded
                except Exception as e:
                    logger.warning(f"Failed to decode part: {str(e)}")
        else:
            # Not multipart
            try:
                payload = message.get_payload(decode=True)
                if payload:
                    charset = message.get_content_charset() or "utf-8"
                    body_text = payload.decode(charset, errors="ignore")
            except Exception as e:
                logger.warning(f"Failed to decode message: {str(e)}")
        
        return body_text.strip(), body_html.strip()

    def _get_attachments_info(
        self,
        message: email.message.Message
    ) -> List[Dict[str, Any]]:
        """
        Extract attachment metadata.
        
        Returns:
            List of attachment info dictionaries
        """
        attachments = []
        
        for part in message.walk():
            content_disposition = str(part.get("Content-Disposition", ""))
            
            if "attachment" in content_disposition:
                filename = part.get_filename()
                if filename:
                    filename = self._decode_header(filename)
                    attachments.append({
                        "filename": filename,
                        "content_type": part.get_content_type(),
                        "size": len(part.get_payload(decode=True) or b""),
                    })
        
        return attachments

    def download_attachment(
        self,
        message: email.message.Message,
        attachment_filename: str,
        save_path: Path
    ) -> Optional[Path]:
        """
        Download a specific attachment.
        
        Args:
            message: Email message object
            attachment_filename: Name of attachment to download
            save_path: Directory to save attachment
            
        Returns:
            Path to saved file or None
        """
        for part in message.walk():
            if part.get_content_disposition() == "attachment":
                filename = part.get_filename()
                if filename and self._decode_header(filename) == attachment_filename:
                    filepath = save_path / filename
                    
                    try:
                        with open(filepath, "wb") as f:
                            f.write(part.get_payload(decode=True))
                        logger.info(f"Downloaded attachment: {filepath}")
                        return filepath
                    except Exception as e:
                        logger.error(f"Failed to save attachment: {str(e)}")
                        return None
        
        return None

    async def fetch_emails_async(
        self,
        folder: str = "INBOX",
        limit: int = 100,
        unseen_only: bool = True,
        since_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Async wrapper for fetching emails.
        
        Args:
            folder: Folder to fetch from
            limit: Maximum number of emails
            unseen_only: Only fetch unread emails
            since_date: Only fetch emails since this date
            
        Returns:
            List of email dictionaries
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self._executor,
            self.fetch_emails,
            folder,
            limit,
            unseen_only,
            since_date
        )
