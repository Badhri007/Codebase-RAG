# embeddings/context_enricher.py
"""Enrich chunks with context metadata for better embeddings."""

from typing import Dict, Any


class ContextEnricher:
    """Adds file path, language, and structural context to chunks."""

    def enrich(self, chunk: Dict[str, Any]) -> str:
        """
        Add metadata to chunk text for better semantic understanding.

        Format: "File: path | Language: lang | Context: info\n\n[code]"

        This helps embeddings understand:
        - File location (src/ vs tests/)
        - Programming language
        - Structural context (class, function)

        Args:
            chunk: Chunk dictionary with text and metadata

        Returns:
            Enriched text string
        """
        parts = []

        # Add file path
        parts.append(f"File: {chunk['file_path']}")

        # Add language if available
        language = chunk.get('language', 'unknown')
        if language and language != 'unknown':
            parts.append(f"Language: {language}")

        # Add structural context if available
        context = chunk.get('context', '')
        if context:
            parts.append(f"Context: {context}")

        # Combine metadata prefix with code
        prefix = " | ".join(parts)
        enriched_text = f"{prefix}\n\n{chunk['text']}"

        return enriched_text
