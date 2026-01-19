# embeddings/embedder.py
"""Create embeddings for text chunks."""

from typing import List
from sentence_transformers import SentenceTransformer
from config.settings import EMBEDDING_MODEL, EMBEDDING_BATCH_SIZE


class Embedder:
    """Handles embedding creation using SentenceTransformer."""

    def __init__(self, model_name: str = None):
        """
        Initialize embedder.

        Args:
            model_name: HuggingFace model name (default: from config)
        """
        self.model = SentenceTransformer(model_name or EMBEDDING_MODEL)

    def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Create embeddings for list of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors (384 dimensions each)
        """
        print(f"Creating embeddings for {len(texts)} texts...")

        embeddings = self.model.encode(
            texts,
            show_progress_bar=True,
            batch_size=EMBEDDING_BATCH_SIZE,
            convert_to_numpy=True
        )

        return embeddings.tolist()
