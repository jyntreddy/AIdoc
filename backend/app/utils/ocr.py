"""OCR utilities using Tesseract."""

import pytesseract
from PIL import Image
from pathlib import Path
from typing import Optional, Dict, Any, List
import cv2
import numpy as np

from ..core.config import settings
from ..core.logging import get_logger

logger = get_logger(__name__)


class OCRProcessor:
    """
    OCR processor using Tesseract for text extraction from images.
    
    Features:
    - Image preprocessing
    - Multi-language support
    - Confidence scores
    - Batch processing
    """

    def __init__(self, languages: str = None, tesseract_cmd: str = None):
        """
        Initialize OCR processor.
        
        Args:
            languages: Languages for OCR (e.g., 'eng', 'eng+fra')
            tesseract_cmd: Path to tesseract executable
        """
        self.languages = languages or settings.OCR_LANGUAGES
        
        if tesseract_cmd or settings.TESSERACT_CMD:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd or settings.TESSERACT_CMD

    def extract_text(
        self,
        image_path: Path,
        preprocess: bool = True,
        config: Optional[str] = None
    ) -> str:
        """
        Extract text from image.
        
        Args:
            image_path: Path to image file
            preprocess: Whether to preprocess image
            config: Custom Tesseract config
            
        Returns:
            Extracted text
        """
        try:
            # Load image
            image = Image.open(image_path)
            
            # Preprocess if requested
            if preprocess:
                image = self._preprocess_image(image)
            
            # Run OCR
            custom_config = config or '--oem 3 --psm 6'
            text = pytesseract.image_to_string(
                image,
                lang=self.languages,
                config=custom_config
            )
            
            logger.info(f"Extracted {len(text)} characters from {image_path}")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error during OCR: {str(e)}", exc_info=True)
            raise

    def extract_text_with_confidence(
        self,
        image_path: Path,
        preprocess: bool = True
    ) -> Dict[str, Any]:
        """
        Extract text with confidence scores.
        
        Args:
            image_path: Path to image file
            preprocess: Whether to preprocess image
            
        Returns:
            Dictionary with text and confidence data
        """
        try:
            image = Image.open(image_path)
            
            if preprocess:
                image = self._preprocess_image(image)
            
            # Get detailed OCR data
            data = pytesseract.image_to_data(
                image,
                lang=self.languages,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text with confidence
            words = []
            confidences = []
            
            for i, word in enumerate(data['text']):
                if word.strip():
                    conf = int(data['conf'][i])
                    if conf > 0:  # Filter out low-confidence detections
                        words.append(word)
                        confidences.append(conf)
            
            text = " ".join(words)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                "text": text,
                "confidence": avg_confidence,
                "word_count": len(words),
                "words": words,
                "confidences": confidences
            }
            
        except Exception as e:
            logger.error(f"Error extracting text with confidence: {str(e)}", exc_info=True)
            raise

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR results.
        
        Args:
            image: PIL Image
            
        Returns:
            Preprocessed PIL Image
        """
        try:
            # Convert to OpenCV format
            img_array = np.array(image)
            
            # Convert to grayscale
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = img_array
            
            # Apply thresholding
            _, thresh = cv2.threshold(
                gray,
                0,
                255,
                cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(thresh)
            
            # Convert back to PIL
            return Image.fromarray(denoised)
            
        except Exception as e:
            logger.warning(f"Image preprocessing failed: {str(e)}, using original")
            return image

    def process_scanned_pdf_images(
        self,
        image_paths: List[Path],
        preprocess: bool = True
    ) -> str:
        """
        Process multiple images from a scanned PDF.
        
        Args:
            image_paths: List of image file paths
            preprocess: Whether to preprocess images
            
        Returns:
            Combined extracted text
        """
        all_text = []
        
        for idx, image_path in enumerate(image_paths):
            try:
                text = self.extract_text(image_path, preprocess=preprocess)
                if text:
                    all_text.append(f"--- Page {idx + 1} ---\n{text}")
            except Exception as e:
                logger.error(f"Failed to process {image_path}: {str(e)}")
        
        return "\n\n".join(all_text)

    def detect_orientation(self, image_path: Path) -> Dict[str, Any]:
        """
        Detect image orientation.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Orientation info dictionary
        """
        try:
            image = Image.open(image_path)
            osd = pytesseract.image_to_osd(image)
            
            # Parse OSD output
            orientation_info = {}
            for line in osd.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    orientation_info[key.strip()] = value.strip()
            
            return orientation_info
            
        except Exception as e:
            logger.error(f"Error detecting orientation: {str(e)}")
            return {}

    def rotate_if_needed(self, image_path: Path) -> Image.Image:
        """
        Auto-rotate image based on detected orientation.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Rotated PIL Image
        """
        try:
            image = Image.open(image_path)
            orientation_info = self.detect_orientation(image_path)
            
            if 'Rotate' in orientation_info:
                rotation = int(orientation_info['Rotate'])
                if rotation != 0:
                    image = image.rotate(-rotation, expand=True)
                    logger.info(f"Rotated image by {rotation} degrees")
            
            return image
            
        except Exception as e:
            logger.warning(f"Auto-rotation failed: {str(e)}")
            return Image.open(image_path)

    def extract_from_bytes(
        self,
        image_bytes: bytes,
        preprocess: bool = True
    ) -> str:
        """
        Extract text from image bytes.
        
        Args:
            image_bytes: Image as bytes
            preprocess: Whether to preprocess image
            
        Returns:
            Extracted text
        """
        try:
            from io import BytesIO
            image = Image.open(BytesIO(image_bytes))
            
            if preprocess:
                image = self._preprocess_image(image)
            
            text = pytesseract.image_to_string(image, lang=self.languages)
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from bytes: {str(e)}", exc_info=True)
            raise
