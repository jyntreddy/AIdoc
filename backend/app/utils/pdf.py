"""PDF text extraction utilities."""

import fitz  # PyMuPDF
from pathlib import Path
from typing import Dict, List, Any, Optional
from io import BytesIO

from ..core.logging import get_logger

logger = get_logger(__name__)


class PDFExtractor:
    """
    Extract text and metadata from PDF files using PyMuPDF.
    
    Features:
    - Text extraction from all pages
    - Metadata extraction (author, title, etc.)
    - Page-by-page extraction
    - Image extraction
    - Table detection
    """

    @staticmethod
    def extract_text(pdf_path: Path) -> str:
        """
        Extract all text from PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text as string
        """
        try:
            doc = fitz.open(pdf_path)
            text_parts = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"--- Page {page_num + 1} ---\n{text}")
            
            doc.close()
            full_text = "\n\n".join(text_parts)
            logger.info(f"Extracted {len(full_text)} characters from {pdf_path}")
            return full_text
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def extract_text_by_page(pdf_path: Path) -> List[str]:
        """
        Extract text page by page.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of text strings, one per page
        """
        try:
            doc = fitz.open(pdf_path)
            pages = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                pages.append(text)
            
            doc.close()
            logger.info(f"Extracted text from {len(pages)} pages")
            return pages
            
        except Exception as e:
            logger.error(f"Error extracting pages from PDF: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def extract_metadata(pdf_path: Path) -> Dict[str, Any]:
        """
        Extract PDF metadata.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary of metadata
        """
        try:
            doc = fitz.open(pdf_path)
            metadata = doc.metadata
            
            # Add additional info
            metadata["page_count"] = len(doc)
            metadata["file_size"] = pdf_path.stat().st_size
            
            # Extract table of contents if available
            toc = doc.get_toc()
            if toc:
                metadata["toc"] = toc
            
            doc.close()
            logger.info(f"Extracted metadata from {pdf_path}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting metadata: {str(e)}", exc_info=True)
            return {}

    @staticmethod
    def extract_images(pdf_path: Path, output_dir: Path) -> List[Path]:
        """
        Extract images from PDF.
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save images
            
        Returns:
            List of paths to extracted images
        """
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            doc = fitz.open(pdf_path)
            image_paths = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    image_filename = f"page_{page_num + 1}_img_{img_index + 1}.{image_ext}"
                    image_path = output_dir / image_filename
                    
                    with open(image_path, "wb") as img_file:
                        img_file.write(image_bytes)
                    
                    image_paths.append(image_path)
            
            doc.close()
            logger.info(f"Extracted {len(image_paths)} images from {pdf_path}")
            return image_paths
            
        except Exception as e:
            logger.error(f"Error extracting images: {str(e)}", exc_info=True)
            return []

    @staticmethod
    def is_scanned_pdf(pdf_path: Path, threshold: float = 0.1) -> bool:
        """
        Detect if PDF is scanned (image-based) or text-based.
        
        Args:
            pdf_path: Path to PDF file
            threshold: Text length threshold (as ratio of file size)
            
        Returns:
            True if PDF appears to be scanned
        """
        try:
            doc = fitz.open(pdf_path)
            
            # Sample first few pages
            sample_pages = min(3, len(doc))
            total_text_length = 0
            
            for page_num in range(sample_pages):
                page = doc[page_num]
                text = page.get_text()
                total_text_length += len(text.strip())
            
            doc.close()
            
            # If very little text, likely scanned
            avg_text_per_page = total_text_length / sample_pages
            is_scanned = avg_text_per_page < 100  # Less than 100 chars per page
            
            logger.info(f"PDF scanned detection: {is_scanned} (avg chars: {avg_text_per_page})")
            return is_scanned
            
        except Exception as e:
            logger.error(f"Error detecting PDF type: {str(e)}")
            return True  # Assume scanned if error

    @staticmethod
    def extract_tables(pdf_path: Path) -> List[Dict[str, Any]]:
        """
        Extract tables from PDF (basic implementation).
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of table data dictionaries
        """
        # TODO: Implement proper table extraction
        # Consider using libraries like camelot-py or tabula-py
        logger.warning("Table extraction not yet fully implemented")
        return []

    @staticmethod
    def get_page_count(pdf_path: Path) -> int:
        """
        Get number of pages in PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Number of pages
        """
        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            doc.close()
            return page_count
        except Exception as e:
            logger.error(f"Error getting page count: {str(e)}")
            return 0

    @staticmethod
    def extract_text_from_bytes(pdf_bytes: bytes) -> str:
        """
        Extract text from PDF bytes.
        
        Args:
            pdf_bytes: PDF file as bytes
            
        Returns:
            Extracted text
        """
        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            text_parts = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(text)
            
            doc.close()
            return "\n\n".join(text_parts)
            
        except Exception as e:
            logger.error(f"Error extracting text from bytes: {str(e)}", exc_info=True)
            raise
