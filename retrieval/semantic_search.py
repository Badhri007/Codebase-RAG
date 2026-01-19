"""Semantic search operations."""

from typing import List, Dict


class SemanticSearch:
    """Performs semantic search over code chunks."""

    def __init__(self, chroma_manager, embedder, include_context: bool = True):
        """
        Initialize semantic search.

        Args:
            chroma_manager: ChromaManager instance
            embedder: Embedder instance
            include_context: Whether queries should include context
        """
        self.chroma = chroma_manager
        self.embedder = embedder
        self.include_context = include_context

    def search(self, collection_name: str, query: str,
              n_results: int = 10) -> Dict:
        """
        Search for relevant code chunks.

        Args:
            collection_name: Name of collection to search
            query: Search query
            n_results: Number of results to return

        Returns:
            Search results dictionary
        """
        # Get collection
        collection = self.chroma.get_collection(collection_name)

        # Create query embedding
        if self.include_context:
            query_text = f"Code search query: {query}"
        else:
            query_text = query

        query_embedding = self.embedder.embed([query_text])[0]

        # Perform search
        results = self.chroma.query(collection, query_embedding, n_results)

        return results
