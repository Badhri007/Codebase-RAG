# database/collection_manager.py
"""Collection CRUD operations."""

from typing import List


class CollectionManager:
    """Manages collection lifecycle operations."""

    def __init__(self, chroma_manager):
        """
        Initialize collection manager.

        Args:
            chroma_manager: ChromaManager instance
        """
        self.chroma = chroma_manager

    def list_collections(self) -> List[str]:
        """
        List all collection names.

        Returns:
            List of collection names
        """
        try:
            collections = self.chroma.client.list_collections()
            return [col.name for col in collections]
        except Exception as e:
            print(f"❌ Error listing collections: {e}")
            return []

    def delete_collection(self, name: str) -> bool:
        """
        Delete a collection.

        Args:
            name: Collection name to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self.chroma.client.delete_collection(name=name)
            print(f"✓ Deleted collection '{name}'")
            return True
        except Exception as e:
            print(f"❌ Error deleting collection: {e}")
            return False

    def collection_exists(self, name: str) -> bool:
        """
        Check if collection exists.

        Args:
            name: Collection name

        Returns:
            True if exists, False otherwise
        """
        return name in self.list_collections()

    def get_collection_info(self, collection) -> dict:
        """
        Get information about a collection.

        Args:
            collection: Collection object

        Returns:
            Dictionary with collection info
        """
        try:
            return {
                'count': collection.count(),
                'metadata': collection.metadata
            }
        except Exception as e:
            return {'error': str(e)}
