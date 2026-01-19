# config/settings.py
"""
Global configuration settings for the RAG system.
Centralized location for all constants and configuration values.
"""

# ============================================================================
# Chunking Configuration
# ============================================================================

CHUNK_SIZE = 1500
"""Maximum characters per code chunk"""

CHUNK_OVERLAP = 400
"""Characters to overlap between consecutive chunks"""

# ============================================================================
# Token Management
# ============================================================================

MAX_TOKENS_PER_CONTEXT = 6000
"""Maximum tokens to send to LLM in context"""

CHARS_PER_TOKEN = 4
"""Rough estimate: 1 token ≈ 4 characters"""

# ============================================================================
# Vector Database Configuration
# ============================================================================

PERSIST_DIR = "./chroma_db"
"""Directory for persistent ChromaDB storage"""

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
"""HuggingFace model for creating embeddings"""

EMBEDDING_BATCH_SIZE = 32
"""Batch size for embedding creation"""

DB_BATCH_SIZE = 1000
"""Batch size for ChromaDB operations"""

INCLUDE_CONTEXT_IN_EMBEDDINGS = True
"""Whether to include file path and language in embeddings"""

# ============================================================================
# Repository Configuration
# ============================================================================

REPOS_DIR = "./data"
"""Directory to store cloned repositories"""

CLONE_DEPTH = 1
"""Git clone depth (1 = shallow clone)"""

# ============================================================================
# File Filtering
# ============================================================================

SKIP_DIRS = {
    '.git', 'node_modules', '__pycache__', 'venv', 'env',
    'dist', 'build', '.idea', '.vscode', 'target', 'bin',
    'vendor', 'pkg', 'coverage', '.next', 'out', '.pytest_cache',
    '__mocks__', '.cache', 'logs', 'tmp', 'temp'
}
"""Directories to skip during file extraction"""

SKIP_FILES = {
    'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml',
    'go.sum', 'Podfile.lock', 'Gemfile.lock', 'composer.lock',
    '.DS_Store', 'Thumbs.db'
}
"""Files to skip during file extraction"""

# ============================================================================
# Context Extraction
# ============================================================================

CONTEXT_SEARCH_LINES = 100
"""Number of lines to search backwards for context"""

MAX_IMPORTS_TO_STORE = 5
"""Maximum number of imports to store in metadata"""

# ============================================================================
# LLM Configuration
# ============================================================================

DEFAULT_LLM_PROVIDER = "claude"
"""Default LLM provider"""

DEFAULT_LLM_MODEL = "claude-sonnet-4-20250514"
"""Default LLM model"""

LLM_TEMPERATURE = 0.1
"""Temperature for LLM responses"""

LLM_MAX_TOKENS = 4096
"""Maximum tokens for LLM response"""

# ============================================================================
# Conversation Management
# ============================================================================

MAX_CONVERSATION_HISTORY = 10
"""Maximum number of messages to keep in conversation history"""

CONVERSATION_CONTEXT_MESSAGES = 6
"""Number of past messages to include in LLM context"""

# ============================================================================
# Diagram Generation
# ============================================================================

ENABLE_DIAGRAMS = True
"""Whether to auto-generate Mermaid diagrams"""

DIAGRAM_KEYWORDS = [
    r'\barchitecture\b', r'\bstructure\b', r'\bflow\b', r'\bworkflow\b',
    r'\bdiagram\b', r'\bvisuali[sz]e\b', r'\bshow\b', r'\bdraw\b',
    r'\bmap\b', r'\bchart\b', r'\bgraph\b', r'\bsequence\b',
    r'\bprocess\b', r'\bschema\b', r'\brelationship\b', r'\bhierarchy\b',
    r'\bdesign\b'
]
"""Regex patterns that suggest diagram generation"""

# ============================================================================
# Retrieval Configuration
# ============================================================================

DEFAULT_N_CHUNKS = 15
"""Default number of chunks to retrieve"""

MIN_N_CHUNKS = 5
"""Minimum number of chunks to retrieve"""

MAX_N_CHUNKS = 30
"""Maximum number of chunks to retrieve"""

# ============================================================================
# API Configuration
# ============================================================================

API_BASE_URLS = {
    "openai": None,  # Uses default
    "qwen": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "llama": "https://api.together.xyz/v1",
}
"""Base URLs for different API providers"""

API_KEY_ENV_VARS = {
    "claude": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "qwen": "QWEN_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "llama": "TOGETHER_API_KEY",
}
"""Environment variable names for API keys"""

DEFAULT_MODELS = {
    "claude": "claude-sonnet-4-20250514",
    "gemini": "gemini-2.0-flash-exp",
    "openai": "gpt-4o",
    "qwen": "qwen2.5-coder-32b-instruct",
    "deepseek": "deepseek-chat",
}
"""Default models for each provider"""
