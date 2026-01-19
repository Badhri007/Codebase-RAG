# extractors/java_extractor.py
"""
Java context extractor.
Extracts class definitions, interfaces, and method definitions.
"""

import re
from .base_extractor import BaseExtractor


class JavaExtractor(BaseExtractor):
    """Extract context from Java code."""

    def extract_class(self, line: str) -> str | None:
        """
        Extract class or interface name.

        Matches:
        - public class ClassName
        - class ClassName
        - public interface InterfaceName
        - interface InterfaceName

        Args:
            line: Single line of code

        Returns:
            Class/interface name if found, None otherwise
        """
        if 'class ' in line or 'interface ' in line:
            match = re.search(r'(?:class|interface)\s+(\w+)', line)
            return match.group(1) if match else None
        return None

    def extract_function(self, line: str) -> str | None:
        """
        Extract method name.

        Matches:
        - public void methodName(
        - private static String methodName(
        - protected int methodName(

        Args:
            line: Single line of code

        Returns:
            Method name if found, None otherwise
        """
        # Check for access modifiers
        if any(mod in line for mod in ['public ', 'private ', 'protected ']):
            # Match: modifier [static] returnType methodName(
            match = re.search(
                r'(?:public|private|protected)\s+(?:static\s+)?[\w<>[\],\s]+\s+(\w+)\s*\(',
                line
            )
            return match.group(1) if match else None

        return None

    def is_import(self, line: str) -> bool:
        """
        Check if line is a Java import statement.

        Matches: import package.Class;

        Args:
            line: Single line of code

        Returns:
            True if import statement, False otherwise
        """
        return line.startswith('import ')
