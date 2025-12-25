"""
FastAPI Backend Server for RAG Local LLM System
100% local processing - no API keys required!
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import logging
import os
import shutil
from pathlib import Path
from typing import Optional

from config import settings
from document_processor import get_document_processor
from vector_store import get_vector_store
from rag_engine import get_rag_engine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Local RAG system with Ollama - 100% private and secure"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Pydantic models
class QuestionRequest(BaseModel):
    question: str

class TextUploadRequest(BaseModel):
    text: str
    source_name: Optional[str] = "direct_input"

class StatusResponse(BaseModel):
    status: str
    message: str
    details: Optional[dict] = None

# Initialize components (lazy loading)
_components_initialized = False

def initialize_components():
    """Initialize all backend components."""
    global _components_initialized
    if not _components_initialized:
        logger.info("Initializing backend components...")
        get_document_processor()
        get_vector_store()
        get_rag_engine()
        _components_initialized = True
        logger.info("Backend components initialized successfully")

@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    initialize_components()

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "RAG Local LLM System API",
        "version": settings.APP_VERSION,
        "status": "running",
        "privacy": "100% local - no data leaves your machine"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        vector_store = get_vector_store()
        doc_count = vector_store.get_collection_count()
        
        return {
            "status": "healthy",
            "documents_indexed": doc_count,
            "model": settings.OLLAMA_MODEL,
            "embedding_model": settings.EMBEDDING_MODEL
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload/file")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload and process a document file.
    Supported formats: PDF, TXT, MD, CSV, JSON
    """
    try:
        # Check file size
        file_size = 0
        content = await file.read()
        file_size = len(content) / (1024 * 1024)  # Convert to MB
        
        if file_size > settings.MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE_MB}MB"
            )
        
        # Save file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, 'wb') as f:
            f.write(content)
        
        logger.info(f"File uploaded: {file.filename} ({file_size:.2f}MB)")
        
        # Process document
        processor = get_document_processor()
        chunks = processor.process_file(str(file_path))
        
        # Add to vector store
        vector_store = get_vector_store()
        texts = [chunk['text'] for chunk in chunks]
        metadatas = [chunk['metadata'] for chunk in chunks]
        ids = [chunk['metadata']['chunk_id'] for chunk in chunks]
        
        vector_store.add_documents(texts, metadatas, ids)
        
        logger.info(f"Document processed: {len(chunks)} chunks indexed")
        
        return {
            "status": "success",
            "filename": file.filename,
            "chunks_created": len(chunks),
            "message": f"Document '{file.filename}' processed and indexed successfully"
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload/text")
async def upload_text(request: TextUploadRequest):
    """Upload and process raw text."""
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        # Process text
        processor = get_document_processor()
        chunks = processor.process_text(request.text, request.source_name)
        
        # Add to vector store
        vector_store = get_vector_store()
        texts = [chunk['text'] for chunk in chunks]
        metadatas = [chunk['metadata'] for chunk in chunks]
        ids = [chunk['metadata']['chunk_id'] for chunk in chunks]
        
        vector_store.add_documents(texts, metadatas, ids)
        
        logger.info(f"Text processed: {len(chunks)} chunks indexed")
        
        return {
            "status": "success",
            "chunks_created": len(chunks),
            "message": "Text processed and indexed successfully"
        }
        
    except Exception as e:
        logger.error(f"Error uploading text: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    """Ask a question and get an answer based on uploaded documents."""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Check if any documents are indexed
        vector_store = get_vector_store()
        doc_count = vector_store.get_collection_count()
        
        if doc_count == 0:
            return {
                "answer": "No documents have been uploaded yet. Please upload some documents first.",
                "sources": [],
                "context_used": False
            }
        
        # Get answer using RAG
        rag_engine = get_rag_engine()
        result = rag_engine.ask(request.question)
        
        logger.info(f"Question answered: {request.question[:100]}...")
        
        return result
        
    except Exception as e:
        logger.error(f"Error answering question: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents")
async def clear_documents():
    """Clear all uploaded documents from the vector store."""
    try:
        vector_store = get_vector_store()
        vector_store.clear_collection()
        
        # Also clear uploaded files
        for file in UPLOAD_DIR.glob("*"):
            if file.is_file():
                file.unlink()
        
        logger.info("All documents cleared")
        
        return {
            "status": "success",
            "message": "All documents cleared successfully"
        }
        
    except Exception as e:
        logger.error(f"Error clearing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/count")
async def get_document_count():
    """Get the number of document chunks indexed."""
    try:
        vector_store = get_vector_store()
        count = vector_store.get_collection_count()
        
        return {
            "count": count,
            "message": f"{count} document chunks indexed"
        }
        
    except Exception as e:
        logger.error(f"Error getting document count: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
