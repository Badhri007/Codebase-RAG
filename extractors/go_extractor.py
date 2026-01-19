# extractors/go_extractor.py
"""
Go language context extractor.
Extracts struct definitions, interfaces, and functions/methods.
"""

import re
from .base_extractor import BaseExtractor


class GoExtractor(BaseExtractor):
    """Extract context from Go code."""

    def extract_class(self, line: str) -> str | None:
        """
        Extract struct or interface name (Go's equivalent to classes).

        Matches:
        - type StructName struct
        - type InterfaceName interface

        Args:
            line: Single line of code

        Returns:
            Struct/interface name if found, None otherwise
        """
        if 'type ' in line:
            # Match struct
            if ' struct' in line:
                match = re.search(r'type\s+(\w+)\s+struct', line)
                return match.group(1) if match else None

            # Match interface
            if ' interface' in line:
                match = re.search(r'type\s+(\w+)\s+interface', line)
                return match.group(1) if match else None

        return None

    def extract_function(self, line: str) -> str | None:
        """
        Extract function or method name.

        Matches:
        - func FunctionName()
        - func (r *Receiver) MethodName()

        Args:
            line: Single line of code

        Returns:
            Function/method name if found, None otherwise
        """
        if line.startswith('func '):
            # Method with receiver: func (r *Receiver) MethodName
            method_match = re.search(r'func\s+\([^)]+\)\s+(\w+)', line)
            if method_match:
                return method_match.group(1)

            # Regular function: func FunctionName
            func_match = re.search(r'func\s+(\w+)', line)
            if func_match:
                return func_match.group(1)

        return None

    def is_import(self, line: str) -> bool:
        """
        Check if line is a Go import statement.

        Matches:
        - import "package"
        - import (

        Args:
            line: Single line of code

        Returns:
            True if import statement, False otherwise
        """
        return line.startswith('import ')
