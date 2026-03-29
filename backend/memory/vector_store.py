"""
NOVA — Vector Memory Store (ChromaDB)
Semantic search over stored memories.
"""

from typing import List, Optional
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class VectorStore:
    """ChromaDB vector store for semantic memory search."""

    def __init__(self):
        self.host = settings.CHROMA_HOST
        self.port = settings.CHROMA_PORT
        self.collection_name = settings.CHROMA_COLLECTION
        self.client = None
        self.collection = None

    async def initialize(self):
        """Connect to ChromaDB and get/create the collection."""
        try:
            import chromadb

            self.client = chromadb.HttpClient(host=self.host, port=self.port)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
            logger.info(f"ChromaDB connected: {self.collection_name}")
        except Exception as e:
            logger.error(f"ChromaDB connection failed: {e}")

    async def add(self, doc_id: str, content: str, metadata: dict = None):
        """Add a document to the vector store."""
        if not self.collection:
            await self.initialize()

        self.collection.add(
            ids=[doc_id],
            documents=[content],
            metadatas=[metadata or {}],
        )

    async def search(self, query: str, n_results: int = 10) -> List[dict]:
        """Search for similar documents."""
        if not self.collection:
            await self.initialize()

        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
        )

        items = []
        for i in range(len(results["ids"][0])):
            items.append({
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "score": results["distances"][0][i] if results["distances"] else 0,
            })
        return items

    async def delete(self, doc_id: str):
        """Delete a document by ID."""
        if not self.collection:
            await self.initialize()
        self.collection.delete(ids=[doc_id])

    async def list_all(self, limit: int = 50) -> List[dict]:
        """List all stored documents."""
        if not self.collection:
            await self.initialize()
        results = self.collection.get(limit=limit)
        items = []
        for i in range(len(results["ids"])):
            items.append({
                "id": results["ids"][i],
                "content": results["documents"][i],
                "metadata": results["metadatas"][i] if results["metadatas"] else {},
            })
        return items
