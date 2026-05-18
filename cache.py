"""
Semantic cache using ChromaDB with local embeddings.
"""

import json
import uuid
from datetime import datetime
from typing import Optional

import chromadb
from sentence_transformers import SentenceTransformer

from config import CHROMA_DB_PATH, COLLECTION_NAME, SIMILARITY_THRESHOLD


class SemanticCache:
    """
    Semantic cache for storing and retrieving email analysis results.
    Uses local sentence-transformers for embeddings (no API needed).
    """

    def __init__(self):
        # Local embedding model (runs on CPU, no API)
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')

        # ChromaDB with persistent storage
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    def _normalize(self, text: str) -> str:
        """Normalize text for consistent embedding"""
        return " ".join(text.lower().split())

    def _embed(self, text: str) -> list[float]:
        """Generate embedding for text"""
        return self.embedder.encode(text).tolist()

    def get(self, email_text: str) -> Optional[dict]:
        """Find semantically similar cached result"""
        if self.collection.count() == 0:
            return None

        normalized = self._normalize(email_text)
        query_embedding = self._embed(normalized)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=1,
            include=["metadatas", "distances"]
        )

        if results["distances"] and results["distances"][0]:
            distance = results["distances"][0][0]
            similarity = 1 - distance

            if similarity >= SIMILARITY_THRESHOLD:
                return json.loads(results["metadatas"][0][0]["result"])

        return None

    def set(self, email_text: str, result: dict):
        """Store email analysis result in cache"""
        normalized = self._normalize(email_text)
        embedding = self._embed(normalized)

        self.collection.add(
            ids=[str(uuid.uuid4())],
            embeddings=[embedding],
            documents=[normalized],
            metadatas=[{
                "result": json.dumps(result),
                "created_at": datetime.now().isoformat()
            }]
        )

    def clear(self):
        """Clear all cached entries"""
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
