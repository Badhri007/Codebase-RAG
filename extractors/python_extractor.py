# extractors/python_extractor.py
"""
Python-specific context extractor.
Extracts class definitions, function definitions, and import statements.
"""

import re
from .base_extractor import BaseExtractor


class PythonExtractor(BaseExtractor):
    """Extract context from Python code."""

    def extract_class(self, line: str) -> str | None:
        """
        Extract Python class name.

        Matches: class ClassName:, class ClassName(Base):

        Args:
            line: Single line of code

        Returns:
            Class name if found, None otherwise
        """
        if line.startswith('class '):
            match = re.match(r'class\s+(\w+)', line)
            return match.group(1) if match else None
        return None

    def extract_function(self, line: str) -> str | None:
        """
        Extract Python function/method name.

        Matches: def function_name(, def function_name():

        Args:
            line: Single line of code

        Returns:
            Function name if found, None otherwise
        """
        if line.startswith('def '):
            match = re.match(r'def\s+(\w+)', line)
            return match.group(1) if match else None
        return None

    def is_import(self, line: str) -> bool:
        """
        Check if line is a Python import statement.

        Matches: import x, from x import y

        Args:
            line: Single line of code

        Returns:
            True if import statement, False otherwise
        """
        return line.startswith('import ') or line.startswith('from ')
