"""
Document processing module for handling various file formats.
Loads, chunks, and prepares documents for RAG.
"""

import os
import logging
from typing import List, Dict, Optional
from pathlib import Path
import uuid

# Document loaders
from langchain.text_splitter import RecursiveCharacterTextSplitter
from pypdf import PdfReader
import pandas as pd
import json

from config import settings

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Process and chunk documents for RAG."""
    
    def __init__(self):
        """Initialize the document processor."""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        logger.info("Document processor initialized")
    
    def load_pdf(self, file_path: str) -> str:
        """
        Load text from a PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        logger.info(f"Loading PDF: {file_path}")
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    def load_text(self, file_path: str) -> str:
        """
        Load text from a text file.
        
        Args:
            file_path: Path to text file
            
        Returns:
            File contents
        """
        logger.info(f"Loading text file: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def load_csv(self, file_path: str) -> str:
        """
        Load and convert CSV to text.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            CSV data as formatted text
        """
        logger.info(f"Loading CSV: {file_path}")
        df = pd.read_csv(file_path)
        # Convert to readable text format
        text = f"CSV Data from {Path(file_path).name}:\n\n"
        text += df.to_string(index=False)
        return text
    
    def load_json(self, file_path: str) -> str:
        """
        Load and convert JSON to text.
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            JSON data as formatted text
        """
        logger.info(f"Loading JSON: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Convert to readable text format
        text = f"JSON Data from {Path(file_path).name}:\n\n"
        text += json.dumps(data, indent=2)
        return text
    
    def load_document(self, file_path: str) -> str:
        """
        Load a document based on its file extension.
        
        Args:
            file_path: Path to the document
            
        Returns:
            Extracted text
            
        Raises:
            ValueError: If file format is not supported
        """
        file_ext = Path(file_path).suffix.lower()
        
        loaders = {
            '.pdf': self.load_pdf,
            '.txt': self.load_text,
            '.md': self.load_text,
            '.csv': self.load_csv,
            '.json': self.load_json,
        }
        
        if file_ext not in loaders:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        return loaders[file_ext](file_path)
    
    def chunk_text(self, text: str, metadata: Optional[Dict] = None) -> List[Dict]:
        """
        Split text into chunks.
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to each chunk
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        logger.info(f"Chunking text ({len(text)} characters)")
        
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Create chunk objects with metadata
        chunk_objects = []
        for i, chunk in enumerate(chunks):
            chunk_metadata = metadata.copy() if metadata else {}
            chunk_metadata['chunk_index'] = i
            chunk_metadata['chunk_id'] = str(uuid.uuid4())
            
            chunk_objects.append({
                'text': chunk,
                'metadata': chunk_metadata
            })
        
        logger.info(f"Created {len(chunk_objects)} chunks")
        return chunk_objects
    
    def process_file(self, file_path: str) -> List[Dict]:
        """
        Process a file: load and chunk it.
        
        Args:
            file_path: Path to the file
            
        Returns:
            List of chunks with metadata
        """
        # Load document
        text = self.load_document(file_path)
        
        # Create metadata
        metadata = {
            'source': Path(file_path).name,
            'file_path': file_path,
            'file_type': Path(file_path).suffix.lower()
        }
        
        # Chunk the text
        chunks = self.chunk_text(text, metadata)
        
        return chunks
    
    def process_text(self, text: str, source_name: str = "direct_input") -> List[Dict]:
        """
        Process raw text input.
        
        Args:
            text: Text to process
            source_name: Name to identify the source
            
        Returns:
            List of chunks with metadata
        """
        metadata = {
            'source': source_name,
            'file_type': 'text'
        }
        
        return self.chunk_text(text, metadata)

# Global processor instance
_processor_instance = None

def get_document_processor() -> DocumentProcessor:
    """Get or create the global document processor instance."""
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = DocumentProcessor()
    return _processor_instance
