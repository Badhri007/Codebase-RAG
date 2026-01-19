# database/chroma_manager.py
"""ChromaDB client setup and query operations."""

from pathlib import Path
import chromadb
from chromadb.config import Settings
from typing import List


class ChromaManager:
    """Manages ChromaDB client and query operations."""

    def __init__(self, persist_dir: str):
        """
        Initialize ChromaDB with persistent storage.

        Args:
            persist_dir: Directory for persistent storage
        """
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            is_persistent=True,
            persist_directory=str(self.persist_dir)
        ))

    def create_collection(self, name: str, metadata: dict = None):
        """
        Create a new collection.

        Args:
            name: Collection name
            metadata: Optional metadata dictionary

        Returns:
            Collection object
        """
        return self.client.create_collection(
            name=name,
            metadata=metadata or {}
        )

    def get_collection(self, name: str):
        """
        Get existing collection.

        Args:
            name: Collection name

        Returns:
            Collection object
        """
        return self.client.get_collection(name=name)

    def query(self, collection, embedding: List[float], n_results: int) -> dict:
        """
        Query collection for similar vectors.

        Args:
            collection: Collection object
            embedding: Query embedding vector
            n_results: Number of results to return

        Returns:
            Query results dictionary
        """
        available = collection.count()
        actual_n = min(n_results, available)

        return collection.query(
            query_embeddings=[embedding],
            n_results=actual_n
        )
