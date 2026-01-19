# indexer/chunk_processor.py
# ============================================================================
"""Process chunks and add metadata."""

from typing import List, Dict, Any
from config.languages import get_extractor_for_language
from extractors.base_extractor import GenericExtractor


class ChunkProcessor:
    """Processes code chunks and adds metadata."""

    def process(self, chunks: List[str], file_path: str,
                full_content: str, language: str,
                text_splitter) -> List[Dict[str, Any]]:
        """
        Process chunks and add complete metadata.

        Args:
            chunks: List of chunk texts
            file_path: Path to source file
            full_content: Full file content
            language: Programming language
            text_splitter: TextSplitter instance

        Returns:
            List of chunks with metadata
        """
        processed_chunks = []

        for i, chunk_text in enumerate(chunks):
            # Calculate line numbers
            start_line, end_line = text_splitter.calculate_line_numbers(
                chunk_text, full_content
            )

            # Extract context
            context = self._extract_context(
                full_content, start_line, language, chunk_text
            )

            processed_chunks.append({
                'text': chunk_text,
                'file_path': file_path,
                'start_line': start_line,
                'end_line': end_line,
                'context': context['rich_context'],
                'chunk_index': i,
                'language': language,
                'parent_class': context.get('parent_class'),
                'parent_function': context.get('parent_function'),
                'imports': context.get('imports', [])
            })

        return processed_chunks

    def _extract_context(self, content: str, start_line: int,
                        language: str, chunk_text: str) -> Dict:
        """Extract structural context using extractors."""
        ExtractorClass = get_extractor_for_language(language)
        extractor = ExtractorClass() if ExtractorClass else GenericExtractor()

        lines = content.split('\n')
        structural = extractor.extract_context(lines, start_line)

        # Build rich context string
        parts = []
        if structural.get('parent_class'):
            parts.append(f"in class {structural['parent_class']}")
        if structural.get('parent_function'):
            parts.append(f"in function {structural['parent_function']}")

        # Fallback to simple context
        simple = self._get_simple_context(chunk_text)
        rich_context = " ".join(parts) if parts else simple

        return {**structural, 'rich_context': rich_context}

    def _get_simple_context(self, chunk_text: str) -> str:
        """Extract first meaningful line as context."""
        lines = [l.strip() for l in chunk_text.strip().split('\n') if l.strip()]
        return lines[0][:100] if lines else ""
