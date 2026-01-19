# core/text_splitter.py
"""
Text chunking operations.
Handles splitting code into semantic chunks.
"""

from typing import List, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP


class TextSplitter:
    """Handles text splitting into chunks."""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        Initialize text splitter.

        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Characters to overlap
        """
        self.chunk_size = chunk_size or CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or CHUNK_OVERLAP

    def split(self, content: str, language: Optional[Language] = None) -> List[str]:
        """
        Split text into chunks.

        Args:
            content: Text to split
            language: Programming language for language-specific splitting

        Returns:
            List of text chunks
        """
        splitter = self._create_splitter(language)
        return splitter.split_text(content)

    def _create_splitter(self, language: Optional[Language]) -> RecursiveCharacterTextSplitter:
        """
        Create appropriate text splitter for language.

        Args:
            language: Programming language

        Returns:
            Text splitter instance
        """
        if language:
            try:
                return RecursiveCharacterTextSplitter.from_language(
                    language=language,
                    chunk_size=self.chunk_size,
                    chunk_overlap=self.chunk_overlap
                )
            except Exception as e:
                print(f"Warning: Language-specific splitter failed for {language}")

        # Fallback to generic splitter
        return RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def calculate_line_numbers(self, chunk_text: str, full_content: str) -> tuple:
        """
        Calculate line numbers for a chunk.

        Args:
            chunk_text: The chunk text
            full_content: Full file content

        Returns:
            Tuple of (start_line, end_line)
        """
        # Find chunk position in original content
        chunk_pos = full_content.find(chunk_text)
        if chunk_pos == -1:
            chunk_pos = 0

        # Count newlines before chunk
        start_line = full_content[:chunk_pos].count('\n') + 1

        # Count newlines in chunk
        end_line = start_line + chunk_text.count('\n')

        return start_line, end_line
