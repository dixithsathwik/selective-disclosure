import re
import io
import logging
from typing import Dict, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class DocumentExtractor:
    """Extract information from documents using various methods"""
    
    def __init__(self):
        # Common field patterns
        self.field_patterns = {
            'name': [
                r'name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
                r'full[_\s]?name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
                r'student[_\s]?name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            ],
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            ],
            'dob': [
                r'(?:dob|date[_\s]?of[_\s]?birth)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b'
            ],
            'degree': [
                r'degree[:\s]+([A-Za-z\s]+)',
                r'program[:\s]+([A-Za-z\s]+)',
            ],
            'university': [
                r'university[:\s]+([A-Za-z\s&]+)',
                r'institution[:\s]+([A-Za-z\s&]+)',
            ],
            'cgpa': [
                r'cgpa[:\s]+(\d+\.?\d*)',
                r'gpa[:\s]+(\d+\.?\d*)',
            ],
            'graduation_year': [
                r'graduation[_\s]?year[:\s]+(\d{4})',
                r'year[:\s]+(\d{4})',
            ],
            'id': [
                r'student[_\s]?id[:\s]+(\w+)',
                r'id[:\s]+(\w+)',
            ]
        }
    
    def extract_from_text(self, text: str) -> Dict[str, str]:
        """Extract fields from text using regex patterns"""
        extracted_fields = {}
        
        for field_name, patterns in self.field_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    value = match.group(1) if match.groups() else match.group(0)
                    extracted_fields[field_name] = value.strip()
                    break  # Take first match
        
        return extracted_fields
    
    def extract_from_pdf_bytes(self, pdf_bytes: bytes) -> Tuple[str, Dict[str, str]]:
        """
        Extract text and fields from PDF bytes
        
        Args:
            pdf_bytes: PDF file content as bytes
            
        Returns:
            tuple: (full_text, extracted_fields)
        """
        try:
            # Try using PyPDF2 first
            try:
                import PyPDF2
                pdf_file = io.BytesIO(pdf_bytes)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                if text.strip():
                    logger.info("Extracted text using PyPDF2")
                    fields = self.extract_from_text(text)
                    return text, fields
            except Exception as e:
                logger.warning(f"PyPDF2 extraction failed: {e}")
            
            # Try pdfminer.six as fallback
            try:
                from pdfminer.high_level import extract_text
                from pdfminer.layout import LAParams
                
                text = extract_text(io.BytesIO(pdf_bytes), laparams=LAParams())
                if text.strip():
                    logger.info("Extracted text using pdfminer")
                    fields = self.extract_from_text(text)
                    return text, fields
            except Exception as e:
                logger.warning(f"pdfminer extraction failed: {e}")
            
            # Return empty if both fail
            logger.warning("Could not extract text from PDF")
            return "", {}
            
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return "", {}
    
    def extract_from_image_bytes(self, image_bytes: bytes) -> Tuple[str, Dict[str, str]]:
        """
        Extract text from image using OCR
        
        Args:
            image_bytes: Image file content as bytes
            
        Returns:
            tuple: (full_text, extracted_fields)
        """
        try:
            import pytesseract
            import cv2
            import numpy as np
            from PIL import Image
            
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                # Try PIL directly
                img = Image.open(io.BytesIO(image_bytes))
                text = pytesseract.image_to_string(img)
            else:
                # Use OpenCV preprocessing for better OCR
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                text = pytesseract.image_to_string(gray)
            
            if text.strip():
                logger.info("Extracted text using OCR")
                fields = self.extract_from_text(text)
                return text, fields
            
            logger.warning("OCR extraction returned empty text")
            return "", {}
            
        except ImportError as e:
            logger.error(f"OCR dependencies not installed: {e}")
            return "", {}
        except Exception as e:
            logger.error(f"OCR extraction error: {e}")
            return "", {}
    
    def extract_from_document(self, document_bytes: bytes, filename: str) -> Dict:
        """
        Extract information from document bytes
        
        Args:
            document_bytes: Document file content
            filename: Document filename
            
        Returns:
            dict: Extracted fields and metadata
        """
        # Detect file type
        is_pdf = filename.lower().endswith('.pdf') or b'%PDF' in document_bytes[:10]
        is_image = any(filename.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif'])
        
        text = ""
        extracted_fields = {}
        
        if is_pdf:
            text, extracted_fields = self.extract_from_pdf_bytes(document_bytes)
        elif is_image:
            text, extracted_fields = self.extract_from_image_bytes(document_bytes)
        
        return {
            'extracted_text': text[:5000],  # Limit text size
            'extracted_fields': extracted_fields,
            'extraction_timestamp': datetime.utcnow().isoformat(),
            'file_type': 'pdf' if is_pdf else ('image' if is_image else 'unknown')
        }
