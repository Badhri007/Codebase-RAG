# extractors/javascript_extractor.py
"""
JavaScript/TypeScript/JSX context extractor.
Handles JS, TS, JSX, TSX files including React components.
"""

import re
from .base_extractor import BaseExtractor


class JavaScriptExtractor(BaseExtractor):
    """Extract context from JavaScript/TypeScript code."""

    def extract_class(self, line: str) -> str | None:
        """
        Extract class name from JavaScript/TypeScript.

        Matches: class ClassName, export class ClassName

        Args:
            line: Single line of code

        Returns:
            Class name if found, None otherwise
        """
        if 'class ' in line:
            match = re.search(r'class\s+(\w+)', line)
            return match.group(1) if match else None
        return None

    def extract_function(self, line: str) -> str | None:
        """
        Extract function name including arrow functions and React components.

        Matches:
        - function functionName
        - const functionName = () =>
        - const ComponentName = () =>
        - export const functionName

        Args:
            line: Single line of code

        Returns:
            Function/component name if found, None otherwise
        """
        # Regular function declaration
        func_match = re.search(r'function\s+(\w+)', line)
        if func_match:
            return func_match.group(1)

        # Arrow function or const component
        # Matches: const Name =, let Name =, var Name =
        arrow_match = re.search(r'(?:const|let|var)\s+(\w+)\s*=', line)
        if arrow_match:
            return arrow_match.group(1)

        # Export default function
        export_match = re.search(r'export\s+default\s+function\s+(\w+)', line)
        if export_match:
            return export_match.group(1)

        return None

    def is_import(self, line: str) -> bool:
        """
        Check if line is an import statement.

        Matches:
        - import x from 'y'
        - const x = require('y')
        - import { x } from 'y'

        Args:
            line: Single line of code

        Returns:
            True if import statement, False otherwise
        """
        return line.startswith('import ') or 'require(' in line
