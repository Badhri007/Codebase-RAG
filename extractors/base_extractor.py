# extractors/base_extractor.py
"""
Base class for language-specific context extractors.
Provides common functionality and interface for all extractors.
"""

from typing import List, Dict, Any
from abc import ABC, abstractmethod
from config.settings import CONTEXT_SEARCH_LINES, MAX_IMPORTS_TO_STORE


class BaseExtractor(ABC):
    """
    Abstract base class for context extraction.

    Subclasses must implement:
    - extract_class(): Find parent class
    - extract_function(): Find parent function
    - extract_imports(): Find import statements
    """

    def extract_context(self, lines: List[str], start_line: int) -> Dict[str, Any]:
        """
        Extract structural context around a code chunk.

        This is the main entry point that calls language-specific methods.

        Args:
            lines: All lines in the file
            start_line: Line number where chunk starts (1-indexed)

        Returns:
            Dictionary with parent_class, parent_function, and imports
        """
        context = {
            'parent_class': None,
            'parent_function': None,
            'imports': []
        }

        # Calculate search range (look back up to CONTEXT_SEARCH_LINES)
        search_start = max(0, start_line - CONTEXT_SEARCH_LINES)

        # Extract structural information
        self._extract_structure(lines, start_line, search_start, context)

        # Extract imports from file header
        self._extract_file_imports(lines, context)

        return context

    def _extract_structure(self, lines: List[str], start_line: int,
                          search_start: int, context: Dict) -> None:
        """
        Extract class and function context by searching backwards.

        Args:
            lines: All lines in file
            start_line: Current line number
            search_start: How far back to search
            context: Dictionary to populate
        """
        for i in range(start_line - 1, search_start, -1):
            if i >= len(lines):
                continue

            line = lines[i].strip()
            if not line:  # Skip empty lines
                continue

            # Look for class if not found yet
            if not context['parent_class']:
                class_name = self.extract_class(line)
                if class_name:
                    context['parent_class'] = class_name

            # Look for function if not found yet
            if not context['parent_function']:
                function_name = self.extract_function(line)
                if function_name:
                    context['parent_function'] = function_name

            # Stop if we found both
            if context['parent_class'] and context['parent_function']:
                break

    def _extract_file_imports(self, lines: List[str], context: Dict) -> None:
        """
        Extract import statements from file header.

        Args:
            lines: All lines in file
            context: Dictionary to populate
        """
        # Check first 50 lines for imports
        for line in lines[:min(50, len(lines))]:
            stripped = line.strip()
            if not stripped:
                continue

            if self.is_import(stripped):
                context['imports'].append(stripped)

                # Limit number of imports stored
                if len(context['imports']) >= MAX_IMPORTS_TO_STORE:
                    break

    # ========================================================================
    # Abstract Methods - Must be implemented by subclasses
    # ========================================================================

    @abstractmethod
    def extract_class(self, line: str) -> str | None:
        """
        Extract class name from a line.

        Args:
            line: Single line of code

        Returns:
            Class name if found, None otherwise
        """
        pass

    @abstractmethod
    def extract_function(self, line: str) -> str | None:
        """
        Extract function name from a line.

        Args:
            line: Single line of code

        Returns:
            Function name if found, None otherwise
        """
        pass

    @abstractmethod
    def is_import(self, line: str) -> bool:
        """
        Check if line is an import statement.

        Args:
            line: Single line of code

        Returns:
            True if line is an import, False otherwise
        """
        pass


class GenericExtractor(BaseExtractor):
    """
    Generic extractor for languages without specialized support.
    Returns None for all extractions (fallback behavior).
    """

    def extract_class(self, line: str) -> str | None:
        """Generic: No class extraction"""
        return None

    def extract_function(self, line: str) -> str | None:
        """Generic: No function extraction"""
        return None

    def is_import(self, line: str) -> bool:
        """Generic: No import detection"""
        return False
