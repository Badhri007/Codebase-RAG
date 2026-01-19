# extractors/__init__.py
"""
Context extractors for different programming languages.
"""

from .base_extractor import BaseExtractor, GenericExtractor
from .python_extractor import PythonExtractor
from .javascript_extractor import JavaScriptExtractor
from .go_extractor import GoExtractor
from .java_extractor import JavaExtractor

__all__ = [
    'BaseExtractor',
    'GenericExtractor',
    'PythonExtractor',
    'JavaScriptExtractor',
    'GoExtractor',
    'JavaExtractor',
]
