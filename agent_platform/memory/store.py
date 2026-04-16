"""ChromaDB vector database integration for long-term memory."""

import logging
import os
from typing import Any, Optional, Union
from uuid import UUID

import chromadb
from chromadb.config import Settings
from chromadb.api.models.Collection import Collection
import numpy as np


logger = logging.getLogger(__name__)


class MemoryStore:
    """Vector database for storing and retrieving conversation memories."""

    def __init__(
        self,
        persist_directory: str = "./chroma_db",
        collection_name: str = "conversations",
    ):
        self.persist_directory = persist_directory
        self.collection_name = collection_name

        # Create persist directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)

        # Initialize Chroma client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False),
        )

        # Get or create collection
        self.collection: Collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},  # Cosine similarity
        )

        logger.info(f"Memory store initialized with collection: {collection_name}")

    def add_memory(
        self,
        conversation_id: UUID,
        content: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> str:
        """
        Add a memory to the vector store.

        Args:
            conversation_id: ID of the conversation
            content: Text content to store
            metadata: Additional metadata to store with the memory

        Returns:
            ID of the stored memory
        """
        memory_id = str(UUID(int=np.random.randint(0, 2**128)))

        metadata = metadata or {}
        metadata["conversation_id"] = str(conversation_id)
        metadata["type"] = metadata.get("type", "message")

        self.collection.add(
            ids=[memory_id],
            documents=[content],
            metadatas=[metadata],
        )

        logger.debug(f"Added memory {memory_id} for conversation {conversation_id}")
        return memory_id

    def search_memories(
        self,
        query: str,
        conversation_id: Optional[UUID] = None,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """
        Search for relevant memories based on a query.

        Args:
            query: Search query
            conversation_id: Optional filter by conversation
            top_k: Number of results to return

        Returns:
            List of memories with id, content, metadata, and distance
        """
        # Build query filter
        where = None
        if conversation_id:
            where = {"conversation_id": str(conversation_id)}

        results = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            where=where,
        )

        memories = []
        if results["ids"] and len(results["ids"][0]) > 0:
            for i, memory_id in enumerate(results["ids"][0]):
                memories.append({
                    "id": memory_id,
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i],
                })

        logger.debug(f"Found {len(memories)} memories for query: {query[:50]}")
        return memories

    def get_conversation_memories(
        self,
        conversation_id: UUID,
    ) -> list[dict[str, Any]]:
        """
        Get all memories for a specific conversation.

        Args:
            conversation_id: ID of the conversation

        Returns:
            List of all memories for the conversation
        """
        results = self.collection.get(
            where={"conversation_id": str(conversation_id)},
        )

        memories = []
        for i, memory_id in enumerate(results["ids"]):
            memories.append({
                "id": memory_id,
                "content": results["documents"][i],
                "metadata": results["metadatas"][i],
            })

        logger.debug(f"Retrieved {len(memories)} memories for conversation {conversation_id}")
        return memories

    def delete_conversation(self, conversation_id: UUID) -> int:
        """
        Delete all memories for a conversation.

        Args:
            conversation_id: ID of the conversation

        Returns:
            Number of memories deleted
        """
        # First get all IDs for this conversation
        results = self.collection.get(
            where={"conversation_id": str(conversation_id)},
        )

        if results["ids"]:
            self.collection.delete(ids=results["ids"])
            logger.info(f"Deleted {len(results['ids'])} memories for conversation {conversation_id}")
            return len(results["ids"])

        return 0

    def clear(self) -> None:
        """Clear all memories from the store."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.warning("Memory store cleared")

    def get_stats(self) -> dict[str, int]:
        """Get statistics about the memory store."""
        return {
            "total_memories": self.collection.count(),
        }


# Global memory store instance
_memory_store: Optional[MemoryStore] = None


def init_memory_store(persist_directory: str = "./chroma_db") -> MemoryStore:
    """Initialize the global memory store."""
    global _memory_store
    _memory_store = MemoryStore(persist_directory=persist_directory)
    return _memory_store


def get_memory_store() -> MemoryStore:
    """Get the global memory store."""
    if _memory_store is None:
        raise RuntimeError("Memory store not initialized. Call init_memory_store first.")
    return _memory_store
