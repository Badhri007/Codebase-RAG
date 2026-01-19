# rag/rag_pipeline.py - UPDATED WITH LLM INTEGRATION
"""
Complete RAG pipeline with LLM integration.
Handles indexing, retrieval, and answer generation.
"""

import os
import re
from dotenv import load_dotenv
from config.settings import (
    PERSIST_DIR, REPOS_DIR, MAX_TOKENS_PER_CONTEXT,
    CHARS_PER_TOKEN, DIAGRAM_KEYWORDS
)
from config.languages import LANGUAGE_MAP
from core import GitManager, FileReader, TextSplitter
from embeddings import Embedder, ContextEnricher
from database.chroma_manager import ChromaManager
from database.collection_manager import CollectionManager
from indexer import RepositoryIndexer, ChunkProcessor
from retrieval import SemanticSearch, ResultFormatter
from llm import ProviderFactory

load_dotenv()


class RAGPipeline:
    """
    Complete RAG pipeline for code question answering.
    Handles indexing, retrieval, and LLM-powered answer generation.
    """

    def __init__(self,
                llm_provider: str = "claude",
                llm_model: str = None,
                api_key: str = None,
                persist_dir: str = None,
                repos_dir: str = None):
        """
        Initialize complete RAG pipeline with LLM.

        Args:
            llm_provider: LLM provider name ('claude', 'openai', 'gemini', etc.)
            llm_model: Model name (optional, uses default)
            api_key: API key (optional, uses environment variable)
            persist_dir: Directory for vector DB storage
            repos_dir: Directory for cloned repositories
        """
        self.persist_dir = persist_dir or PERSIST_DIR
        self.repos_dir = repos_dir or REPOS_DIR

        # Initialize all components
        print(f"Initializing RAG Pipeline with {llm_provider}...")

        # Core components
        self.git_manager = GitManager()
        self.file_reader = FileReader()
        self.text_splitter = TextSplitter()
        self.chunk_processor = ChunkProcessor()

        # Embedding components
        self.embedder = Embedder()
        self.context_enricher = ContextEnricher()

        # Database components
        self.chroma_manager = ChromaManager(self.persist_dir)
        self.collection_manager = CollectionManager(self.chroma_manager)

        # Indexer
        self.indexer = RepositoryIndexer(
            self.git_manager, self.file_reader, self.text_splitter,
            self.chunk_processor, self.embedder, self.context_enricher,
            self.chroma_manager, self.collection_manager
        )

        # Retrieval
        self.searcher = SemanticSearch(self.chroma_manager, self.embedder)
        self.formatter = ResultFormatter()

        # LLM Provider
        self.llm_provider_name = llm_provider
        self.llm_model = llm_model
        self.llm = ProviderFactory.create_provider(llm_provider, llm_model, api_key)

        # State
        self.current_repo = None
        self.conversation_history = []

        print(f"✓ RAG Pipeline initialized")
        print(f"  LLM: {llm_provider} ({self.llm.model})")
        print(f"  Storage: {self.persist_dir}")

    def index_repository(self, repo_url: str, force_reindex: bool = False):
        """Index a GitHub repository."""
        self.indexer.index(repo_url, self.repos_dir, force_reindex)
        self.current_repo = self.git_manager.extract_repo_name(repo_url)

    def load_repository(self, repo_name: str) -> bool:
        """Load a previously indexed repository."""
        if self.collection_manager.collection_exists(repo_name):
            self.current_repo = repo_name
            print(f"✓ Loaded repository: {repo_name}")
            return True
        else:
            print(f"⚠️  Repository '{repo_name}' not found")
            return False

    def list_repositories(self) -> list:
        """List all indexed repositories."""
        return self.collection_manager.list_collections()

    def delete_repository(self, repo_name: str) -> bool:
        """Delete a repository from storage."""
        success = self.collection_manager.delete_collection(repo_name)
        if success and self.current_repo == repo_name:
            self.current_repo = None
        return success

    def answer_question(self, question: str, n_chunks: int = 15) -> dict:
        """
        Answer a question about the codebase using RAG + LLM.

        Args:
            question: User question
            n_chunks: Number of code chunks to retrieve

        Returns:
            Dictionary with 'answer' and optional 'mermaid_diagram'
        """
        if not self.current_repo:
            raise Exception("No repository loaded. Call load_repository() or index_repository() first.")

        print(f"Answering question: {question}")

        # 1. Retrieve relevant chunks
        chunks = self.searcher.search(self.current_repo, question, n_chunks)
        formatted_chunks = self.formatter.format(chunks)
        print(f"  Retrieved {len(formatted_chunks)} chunks")

        # 2. Build context
        context = self._build_context(formatted_chunks)

        # 3. Check if diagram needed
        needs_diagram = self._should_create_diagram(question)

        # 4. Create prompt
        prompt = self._create_prompt(context, question, needs_diagram)

        # 5. Get LLM response
        print(f"  Querying {self.llm_provider_name}...")
        messages = self._prepare_messages(prompt)
        answer = self.llm.chat(messages, temperature=0.1, max_tokens=4096)

        # 6. Extract diagram if present
        result = self._extract_diagram(answer)

        # 7. Update conversation history
        self._update_history(question, answer)

        return result

    def _build_context(self, chunks: list, max_tokens: int = None) -> str:
        """Build context from chunks."""
        max_tokens = max_tokens or MAX_TOKENS_PER_CONTEXT

        parts = []
        for chunk in chunks:
            header = f"File: {chunk['file_path']} (Lines {chunk['start_line']}-{chunk['end_line']}) [{chunk['language']}]"
            if chunk.get('context'):
                header += f"\nContext: {chunk['context']}"
            parts.append(f"{header}\n```\n{chunk['text']}\n```")

        # Trim if needed
        full_context = "\n\n".join(parts)
        estimated_tokens = len(full_context) // CHARS_PER_TOKEN

        if estimated_tokens <= max_tokens:
            return full_context

        # Trim from end
        print(f"  ⚠ Trimming context from {estimated_tokens} to {max_tokens} tokens")
        trimmed = []
        current_tokens = 0

        for part in parts:
            part_tokens = len(part) // CHARS_PER_TOKEN
            if current_tokens + part_tokens <= max_tokens:
                trimmed.append(part)
                current_tokens += part_tokens
            else:
                break

        return "\n\n".join(trimmed)

    def _should_create_diagram(self, question: str) -> bool:
        """Check if question needs a diagram."""
        question_lower = question.lower()
        return any(re.search(pattern, question_lower) for pattern in DIAGRAM_KEYWORDS)

    def _create_prompt(self, context: str, question: str, needs_diagram: bool) -> str:
        """Create prompt for LLM."""
        diagram_instruction = ""
        if needs_diagram:
            diagram_instruction = """

**IMPORTANT: Create a Mermaid diagram to visualize your answer and it should be understandable even for new person to the codebase.**
- Use appropriate diagram type: flowchart (TD/LR), sequenceDiagram, classDiagram, erDiagram
- Place diagram in ```mermaid code block
- Keep it clear and focused on key elements and add the functional keywords or do whatever to make the diagram to understand and visualise the answer detailly.
- Diagram should be very clear and understandable with clear functional descriptive edges and nodes or whatever.
- Example:
```mermaid
flowchart TD
    A[Start] --> B[Process]
    B --> C[End]
```
"""

        return f"""Based on the following code from the repository, answer the question.

**Retrieved Code Context:**
{context}

**Question:** {question}

**Instructions:**
- Answer based ONLY on the code context provided
- Provide the overall answer descriptively with respect to the query and answer it detailly first.
- Then, explain before each code piece relevantly and with respect to query and towards answer. Since functionally also, answer should be understandable first by approach.
- Be specific and reference file names and line numbers
- If context is insufficient, say so clearly
- Provide code examples when helpful
- Focus on source code files (.js, .py, etc.){diagram_instruction}"""

    def _prepare_messages(self, prompt: str) -> list:
        """Prepare messages for LLM including conversation history."""
        messages = []

        # Add recent conversation history (last 6 messages)
        for msg in self.conversation_history[-6:]:
            messages.append(msg)

        # Add current prompt
        messages.append({"role": "user", "content": prompt})

        return messages

    def _extract_diagram(self, answer: str) -> dict:
        """Extract Mermaid diagram from answer if present."""
        result = {
            'answer': answer,
            'mermaid_diagram': None
        }

        # Extract mermaid code blocks
        mermaid_pattern = r'```mermaid\n(.*?)```'
        mermaid_matches = re.findall(mermaid_pattern, answer, re.DOTALL)

        if mermaid_matches:
            result['mermaid_diagram'] = mermaid_matches[0].strip()
            # Remove mermaid code from answer
            result['answer'] = re.sub(mermaid_pattern, '', answer, flags=re.DOTALL).strip()

        return result

    def _update_history(self, question: str, answer: str):
        """Update conversation history."""
        self.conversation_history.append({"role": "user", "content": question})
        self.conversation_history.append({"role": "assistant", "content": answer})

        # Keep only last 10 messages
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]

    def clear_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []
        print("Conversation history cleared")

    def switch_llm(self, provider: str, model: str = None, api_key: str = None):
        """
        Switch to a different LLM provider.

        Args:
            provider: Provider name
            model: Optional model name
            api_key: Optional API key
        """
        print(f"Switching to {provider}...")
        self.llm_provider_name = provider
        self.llm_model = model
        self.llm = ProviderFactory.create_provider(provider, model, api_key)
        print(f"✓ Switched to {provider} ({self.llm.model})")

    def get_config(self) -> dict:
        """Get current configuration."""
        return {
            "current_repo": self.current_repo,
            "persist_dir": self.persist_dir,
            "repos_dir": self.repos_dir,
            "indexed_repos": len(self.list_repositories()),
            "llm_provider": self.llm_provider_name,
            "llm_model": self.llm.model
        }
