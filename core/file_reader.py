# core/file_reader.py
"""
File I/O operations.
Handles reading files with encoding fallback and filtering.
"""

from typing import List, Dict, Optional
from pathlib import Path
from config.settings import SKIP_DIRS, SKIP_FILES
from config.languages import SPECIAL_FILENAMES


class FileReader:
    """Handles file reading and filtering operations."""

    def read_safe(self, file_path: str) -> Optional[str]:
        """
        Safely read file with multiple encoding attempts.

        Args:
            file_path: Path to the file

        Returns:
            File content as string, or None if reading fails
        """
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeError):
                continue
            except Exception:
                return None

        return None

    def should_skip(self, file_path: Path) -> bool:
        """
        Check if path should be skipped.

        Args:
            file_path: Path to check

        Returns:
            True if should skip, False otherwise
        """
        # Skip directories from config
        if any(skip in file_path.parts for skip in SKIP_DIRS):
            return True

        # Skip files from config
        if file_path.name in SKIP_FILES:
            return True

        return False

    def is_code_file(self, file_path: Path, code_extensions: Dict) -> bool:
        """
        Check if file is a code file we want to process.

        Args:
            file_path: Path to file
            code_extensions: Dictionary of supported extensions

        Returns:
            True if code file, False otherwise
        """
        ext = file_path.suffix.lower()
        filename = file_path.name.lower()

        return (ext in code_extensions or filename in SPECIAL_FILENAMES)

    def extract_code_files(self, repo_path: str, code_extensions: Dict) -> List[Dict]:
        """
        Extract all code files from repository.

        Args:
            repo_path: Path to repository
            code_extensions: Dictionary of supported extensions

        Returns:
            List of file dictionaries with path, content, extension, language
        """
        print("Extracting code files...")
        code_files = []
        repo_path_obj = Path(repo_path)

        for file_path in repo_path_obj.rglob('*'):
            # Skip non-files
            if not file_path.is_file():
                continue

            # Skip based on rules
            if self.should_skip(file_path):
                continue

            # Check if code file
            if not self.is_code_file(file_path, code_extensions):
                continue

            # Read file content
            content = self.read_safe(str(file_path))
            if not content:
                continue

            # Get language
            ext = file_path.suffix.lower()
            filename = file_path.name.lower()
            language = code_extensions.get(ext) or SPECIAL_FILENAMES.get(filename)

            code_files.append({
                'path': str(file_path.relative_to(repo_path_obj)),
                'content': content,
                'extension': ext or filename,
                'language': language
            })

        print(f"✓ Found {len(code_files)} code files")
        return code_files
