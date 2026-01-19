# config/languages.py
"""
Language definitions and mappings.
Defines supported file extensions and their corresponding extractors.
"""

from langchain_text_splitters import Language
from typing import Dict, Type, Optional

from extractors.python_extractor import PythonExtractor
from extractors.javascript_extractor import JavaScriptExtractor
from extractors.go_extractor import GoExtractor
from extractors.java_extractor import JavaExtractor

# ============================================================================
# File Extension to Language Mapping
# ============================================================================

LANGUAGE_MAP: Dict[str, Optional[Language]] = {
    # Python
    '.py': Language.PYTHON,

    # JavaScript & TypeScript
    '.js': Language.JS,
    '.jsx': Language.JS,
    '.ts': Language.TS,
    '.tsx': Language.TS,
    '.mjs': Language.JS,
    '.cjs': Language.JS,

    # Java
    '.java': Language.JAVA,

    # Go
    '.go': Language.GO,

    # C/C++
    '.c': Language.CPP,
    '.cpp': Language.CPP,
    '.h': Language.CPP,
    '.hpp': Language.CPP,

    # C#
    '.cs': Language.CSHARP,

    # Rust
    '.rs': Language.RUST,

    # Ruby
    '.rb': Language.RUBY,

    # PHP
    '.php': Language.PHP,

    # Swift
    '.swift': Language.SWIFT,

    # Kotlin
    '.kt': Language.KOTLIN,
    '.kts': Language.KOTLIN,

    # Scala
    '.scala': Language.SCALA,

    # Markup & Config (no language-specific splitting)
    '.html': Language.HTML,
    '.vue': Language.HTML,
    '.md': Language.MARKDOWN,
    '.json': None,
    '.xml': Language.HTML,
    '.yaml': None,
    '.yml': None,
    '.txt': None,
    '.ini': None,
    '.cfg': None,
    '.conf': None,
    '.toml': None,
    '.env': None,
}

# ============================================================================
# Language to Extractor Mapping
# ============================================================================

# This will be populated after extractors are created
EXTRACTOR_MAP: Dict[str, Type] = {
    'python': PythonExtractor,
    'javascript': JavaScriptExtractor,
    'js': JavaScriptExtractor,
    'jsx': JavaScriptExtractor,
    'typescript': JavaScriptExtractor,
    'ts': JavaScriptExtractor,
    'tsx': JavaScriptExtractor,
    'go': GoExtractor,
    'java': JavaExtractor,
}

# ============================================================================
# Special Filenames (no extension)
# ============================================================================

SPECIAL_FILENAMES = {
    'makefile': None,
    'dockerfile': None,
    'rakefile': Language.RUBY,
    'gemfile': Language.RUBY,
}

# ============================================================================
# Helper Functions
# ============================================================================

def get_language_for_extension(ext: str) -> Optional[Language]:
    """
    Get Language enum for file extension.

    Args:
        ext: File extension (e.g., '.py', '.js')

    Returns:
        Language enum or None if not supported
    """
    return LANGUAGE_MAP.get(ext.lower())


def get_extractor_for_language(language: str) -> Optional[Type]:
    """
    Get extractor class for language.

    Args:
        language: Language name (e.g., 'python', 'javascript')

    Returns:
        Extractor class or None if no specialized extractor exists
    """
    return EXTRACTOR_MAP.get(language.lower())


def is_supported_extension(ext: str) -> bool:
    """
    Check if file extension is supported.

    Args:
        ext: File extension

    Returns:
        True if supported, False otherwise
    """
    return ext.lower() in LANGUAGE_MAP


def get_all_supported_extensions() -> list:
    """
    Get list of all supported file extensions.

    Returns:
        List of extensions
    """
    return list(LANGUAGE_MAP.keys())


# ============================================================================
# Language Groups (for UI/reporting)
# ============================================================================

LANGUAGE_GROUPS = {
    'Web': ['.js', '.jsx', '.ts', '.tsx', '.html', '.css', '.vue'],
    'Backend': ['.py', '.java', '.go', '.rb', '.php', '.rs'],
    'Systems': ['.c', '.cpp', '.h', '.hpp', '.rs', '.go'],
    'Mobile': ['.java', '.kt', '.swift', '.tsx'],
    'Config': ['.json', '.yaml', '.yml', '.toml', '.ini', '.cfg'],
    'Documentation': ['.md', '.txt'],
}


def get_language_group(ext: str) -> Optional[str]:
    """
    Get language group for extension.

    Args:
        ext: File extension

    Returns:
        Group name or None
    """
    for group, extensions in LANGUAGE_GROUPS.items():
        if ext.lower() in extensions:
            return group
    return None
