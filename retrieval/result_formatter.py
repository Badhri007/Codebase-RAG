# retrieval/result_formatter.py

"""Format search results into structured chunks."""

from typing import List, Dict


class ResultFormatter:
    """Formats ChromaDB search results."""

    def format(self, results: Dict) -> List[Dict]:
        """
        Format ChromaDB results into structured chunks.

        Args:
            results: Raw results from ChromaDB

        Returns:
            List of formatted chunk dictionaries
        """
        chunks = []

        for i in range(len(results['ids'][0])):
            meta = results['metadatas'][0][i]

            chunk = {
                'text': results['documents'][0][i],
                'file_path': meta['file_path'],
                'start_line': int(meta['start_line']),
                'end_line': int(meta['end_line']),
                'context': meta.get('context', ''),
                'language': meta.get('language', 'unknown'),
                'distance': results['distances'][0][i] if 'distances' in results else None
            }

            # Add optional metadata
            if 'parent_class' in meta:
                chunk['parent_class'] = meta['parent_class']
            if 'parent_function' in meta:
                chunk['parent_function'] = meta['parent_function']

            chunks.append(chunk)

        return chunks
