# embeddings/__init__.py
"""Embedding creation and enrichment."""

from .embedder import Embedder
from .context_enricher import ContextEnricher

__all__ = ['Embedder', 'ContextEnricher']
