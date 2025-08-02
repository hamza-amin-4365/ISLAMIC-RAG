"""Islamic RAG System - Production-ready RAG for Islamic texts."""

from .core.rag_system import IslamicRAG
from .core.config import Config

__version__ = "1.0.0"
__all__ = ["IslamicRAG", "Config"]