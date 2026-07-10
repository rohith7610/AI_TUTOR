"""
Document Processing Module

This module handles text extraction from various file formats including
PDF, CSV, TXT, and DOC/DOCX files. It provides utilities for processing
uploaded documents and preparing them for vector storage.
"""

import os
import pandas as pd
from typing import List, Optional
import PyPDF2
from docx import Document

class DocumentProcessor:
    """
    Handles text extraction and processing from various document formats.
    
    Supports PDF, CSV, TXT, and DOC/DOCX file formats with automatic
    text extraction and preprocessing for vector storage.
    """
    
    def __init__(self):
        """Initialize the document processor."""
        self.supported_formats = {
            '.txt': self._extract_txt,
            '.csv': self._extract_csv,
            '.pdf': self._extract_pdf,
            '.doc': self._extract_docx,
            '.docx': self._extract_docx
        }
    
    def extract_text(self, file_path: str) -> Optional[str]:
        """
        Extract text from a file based on its extension.
        
        Args:
            file_path (str): Path to the file to process
            
        Returns:
            Optional[str]: Extracted text content or None if processing failed
        """
        try:
            # Get file extension
            _, ext = os.path.splitext(file_path.lower())
            
            # Check if format is supported
            if ext not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {ext}")
            
            # Extract text using appropriate method
            return self.supported_formats[ext](file_path)
            
        except Exception as e:
            print(f"Error processing file {file_path}: {str(e)}")
            return None
    
    def _extract_txt(self, file_path: str) -> str:
        """
        Extract text from a TXT file.
        
        Args:
            file_path (str): Path to the TXT file
            
        Returns:
            str: Extracted text content
        """
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    def _extract_csv(self, file_path: str) -> str:
        """
        Extract text from a CSV file by converting to readable format.
        
        Args:
            file_path (str): Path to the CSV file
            
        Returns:
            str: CSV content converted to readable text
        """
        try:
            df = pd.read_csv(file_path)
            # Convert DataFrame to string representation
            return df.to_string(index=False)
        except Exception as e:
            # Fallback to raw text reading
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
    
    def _extract_pdf(self, file_path: str) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            file_path (str): Path to the PDF file
            
        Returns:
            str: Extracted text content
        """
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            print(f"Error extracting PDF text: {str(e)}")
            return ""
    
    def _extract_docx(self, file_path: str) -> str:
        """
        Extract text from a DOC/DOCX file.
        
        Args:
            file_path (str): Path to the DOC/DOCX file
            
        Returns:
            str: Extracted text content
        """
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            print(f"Error extracting DOCX text: {str(e)}")
            return ""
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks for better vector processing.
        
        Args:
            text (str): Text to chunk
            chunk_size (int): Maximum size of each chunk
            overlap (int): Number of characters to overlap between chunks
            
        Returns:
            List[str]: List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this isn't the last chunk, try to break at a sentence boundary
            if end < len(text):
                # Look for sentence endings near the end of the chunk
                for i in range(end, max(start + chunk_size - 100, start), -1):
                    if text[i] in '.!?':
                        end = i + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position, accounting for overlap
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def validate_file(self, file_path: str) -> bool:
        """
        Validate if a file can be processed.
        
        Args:
            file_path (str): Path to the file to validate
            
        Returns:
            bool: True if file is valid and supported
        """
        if not os.path.exists(file_path):
            return False
        
        _, ext = os.path.splitext(file_path.lower())
        return ext in self.supported_formats 