"""FastAPI application for English Islamic RAG system."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
from loguru import logger
import tempfile
import os

from ..core.rag_system import IslamicRAG


# Global RAG system instance
rag_system: Optional[IslamicRAG] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan."""
    global rag_system
    # Startup
    try:
        logger.info("Initializing English Islamic RAG system...")
        rag_system = IslamicRAG()
        rag_system.initialize()
        logger.info("English Islamic RAG system initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize RAG system: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down English Islamic RAG system...")


# Pydantic models
class QueryRequest(BaseModel):
    question: str
    top_k: int = 5


class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[Dict[str, Any]]
    metadata: Dict[str, Any]


class IngestResponse(BaseModel):
    message: str
    status: str
    file_info: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    status: str
    components: Dict[str, Any]


# Initialize FastAPI app
app = FastAPI(
    title="English Islamic RAG API",
    description="Production-ready RAG system for English Islamic texts (Quran)",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        health_status = rag_system.health_check()
        return HealthResponse(
            status="healthy" if health_status["initialized"] else "unhealthy",
            components=health_status["components"]
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Query the Islamic RAG system."""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        result = rag_system.query(
            question=request.question,
            top_k=request.top_k
        )
        return QueryResponse(**result)
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))





@app.post("/ingest", response_model=IngestResponse)
async def ingest_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    data_type: str = "quran"
):
    """Upload and ingest a PDF file into the RAG system."""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="RAG system not initialized")

    # Validate file type
    if not file.filename or not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Run ingestion in background
        background_tasks.add_task(
            _ingest_and_cleanup,
            rag_system,
            temp_file_path,
            data_type
        )

        return IngestResponse(
            message=f"PDF '{file.filename}' uploaded and ingestion started",
            status="processing",
            file_info={
                "filename": file.filename,
                "size": len(content),
                "type": data_type
            }
        )
    except Exception as e:
        logger.error(f"PDF upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _ingest_and_cleanup(rag_system: IslamicRAG, file_path: str, data_type: str):
    """Helper function to ingest PDF and cleanup temporary file."""
    try:
        rag_system.ingest_data(file_path, data_type)
        logger.info(f"Successfully ingested PDF from {file_path}")
    except Exception as e:
        logger.error(f"PDF ingestion failed for {file_path}: {e}")
    finally:
        # Cleanup temporary file
        try:
            os.unlink(file_path)
            logger.info(f"Cleaned up temporary file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup temporary file {file_path}: {e}")


@app.get("/collection/info")
async def get_collection_info():
    """Get vector store collection information."""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="RAG system not initialized")

    try:
        info = rag_system.vector_store.get_collection_info()
        return info
    except Exception as e:
        logger.error(f"Failed to get collection info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    print("\n🚀 English Islamic RAG API")
    print("📚 Specialized for English Quran content")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("🌐 API Server: http://localhost:8000\n")
    uvicorn.run(
        "islamicRAG.api.main:app",
        host="localhost",
        port=8000,
        reload=False
    )