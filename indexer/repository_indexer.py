# indexer/repository_indexer.py
# ============================================================================
"""Main repository indexing orchestrator."""

from typing import Dict
from tqdm import tqdm
from config.settings import DB_BATCH_SIZE, INCLUDE_CONTEXT_IN_EMBEDDINGS
from config.languages import LANGUAGE_MAP


class RepositoryIndexer:
    """Orchestrates the entire repository indexing process."""

    def __init__(self, git_manager, file_reader, text_splitter,
                 chunk_processor, embedder, context_enricher,
                 chroma_manager, collection_manager):
        """Initialize with all required components."""
        self.git = git_manager
        self.file_reader = file_reader
        self.splitter = text_splitter
        self.processor = chunk_processor
        self.embedder = embedder
        self.enricher = context_enricher
        self.chroma = chroma_manager
        self.collections = collection_manager
        self.current_collection = None

    def index(self, repo_url: str, repos_dir: str, force_reindex: bool = False):
        """
        Index a complete repository.

        Args:
            repo_url: GitHub repository URL
            repos_dir: Directory to store repositories
            force_reindex: Force re-indexing even if exists
        """
        print("\n" + "="*60)
        print("Starting Repository Indexing")
        print("="*60 + "\n")

        collection_name = self.git.extract_repo_name(repo_url)

        # Check if exists
        if self.collections.collection_exists(collection_name) and not force_reindex:
            collection = self.chroma.get_collection(collection_name)
            count = collection.count()
            print(f"✓ Collection '{collection_name}' exists with {count} chunks")
            print("Use force_reindex=True to re-index")
            self.current_collection = collection
            return

        # Delete if force reindex
        if force_reindex and self.collections.collection_exists(collection_name):
            self.collections.delete_collection(collection_name)

        # Clone repository
        repo_path = self.git.clone_repository(repos_dir, repo_url)

        # Extract code files
        code_files = self.file_reader.extract_code_files(repo_path, LANGUAGE_MAP)

        if not code_files:
            raise Exception("No code files found in repository")

        # Process all files
        all_chunks = []
        print("Chunking code files...")

        for file_data in tqdm(code_files, desc="Processing files"):
            # Split into chunks
            chunks = self.splitter.split(file_data['content'], file_data['language'])

            # Add metadata
            lang_str = file_data['language'].value if file_data['language'] else 'unknown'
            processed = self.processor.process(
                chunks, file_data['path'], file_data['content'],
                lang_str, self.splitter
            )
            all_chunks.extend(processed)

        print(f"✓ Created {len(all_chunks)} chunks")

        # Create embeddings
        print("Creating embeddings...")
        if INCLUDE_CONTEXT_IN_EMBEDDINGS:
            texts = [self.enricher.enrich(c) for c in all_chunks]
        else:
            texts = [c['text'] for c in all_chunks]

        embeddings = self.embedder.embed(texts)

        # Store in database
        self._store_in_database(collection_name, repo_url, all_chunks, embeddings)

        print("\n" + "="*60)
        print("✓ Repository successfully indexed!")
        print("="*60 + "\n")

    def _store_in_database(self, name: str, url: str, chunks: list, embeddings: list):
        """Store chunks and embeddings in ChromaDB."""
        # Create collection
        collection = self.chroma.create_collection(name, {"repo_url": url})
        self.current_collection = collection

        # Prepare data
        ids = [f"chunk_{i}" for i in range(len(chunks))]
        documents = [c['text'] for c in chunks]
        metadatas = [self._prepare_metadata(c) for c in chunks]

        # Add in batches
        print("Storing in vector database...")
        for i in tqdm(range(0, len(ids), DB_BATCH_SIZE), desc="Storing batches"):
            end = min(i + DB_BATCH_SIZE, len(ids))
            collection.add(
                ids=ids[i:end],
                embeddings=embeddings[i:end],
                documents=documents[i:end],
                metadatas=metadatas[i:end]
            )

    def _prepare_metadata(self, chunk: Dict) -> Dict[str, str]:
        """Prepare metadata for ChromaDB (all values must be strings)."""
        meta = {
            'file_path': chunk['file_path'],
            'start_line': str(chunk['start_line']),
            'end_line': str(chunk['end_line']),
            'context': chunk['context'],
            'chunk_index': str(chunk['chunk_index']),
            'language': chunk['language']
        }

        if chunk.get('parent_class'):
            meta['parent_class'] = chunk['parent_class']
        if chunk.get('parent_function'):
            meta['parent_function'] = chunk['parent_function']

        return meta
