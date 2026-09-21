"""
Local Vector Store Module
=========================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from pathlib import Path
import numpy as np
import json
import joblib
from typing import List, Dict, Any, Optional


class LocalVectorStore:
    """
    High-speed, auditable vector database supporting dense cosine similarity search,
    exact metadata filtering, and persistent disk serialization.
    """
    def __init__(self, embedder=None):
        self.embedder = embedder
        self.vectors: Optional[np.ndarray] = None
        self.chunks: List[Dict[str, Any]] = []

    def build(self, chunks: List[Dict[str, Any]], embedder):
        """Indexes all chunk records, fits the embedding space, and stores vectors."""
        self.embedder = embedder
        self.chunks = chunks
        texts = [chunk["text"] for chunk in chunks]
        
        # Fit embedder on all chunk text
        self.embedder.fit(texts)
        self.vectors = self.embedder.embed_documents(texts)
        return self

    def search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Executes semantic cosine similarity search with optional metadata pre-filtering.
        Returns top-k most relevant chunks with similarity scores and full provenance metadata.
        """
        if self.vectors is None or self.embedder is None:
            raise ValueError("Vector store has not been built or loaded!")

        # 1. Apply metadata filtering if specified
        valid_indices = list(range(len(self.chunks)))
        if filters:
            for key, target_val in filters.items():
                valid_indices = [
                    i for i in valid_indices
                    if self.chunks[i].get(key) == target_val
                ]

        if not valid_indices:
            return []

        # 2. Embed query vector
        query_vec = self.embedder.embed_query(query).reshape(1, -1)

        # 3. Compute cosine similarity (dot product of normalized vectors)
        filtered_vectors = self.vectors[valid_indices]
        similarity_scores = np.dot(filtered_vectors, query_vec.T).flatten()

        # 4. Rank by descending similarity
        top_sub_indices = np.argsort(similarity_scores)[::-1][:top_k]

        results = []
        for sub_idx in top_sub_indices:
            orig_idx = valid_indices[sub_idx]
            chunk_data = dict(self.chunks[orig_idx])
            chunk_data["similarity_score"] = float(round(similarity_scores[sub_idx], 4))
            results.append(chunk_data)

        return results

    def save(self, output_dir: str = "data/vector_store"):
        """Persists the vector index, chunk metadata, and embedder artifacts to disk."""
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        vectors_file = out_path / "vectors.npy"
        chunks_file = out_path / "chunks_metadata.json"
        embedder_file = out_path / "embedder.pkl"

        np.save(vectors_file, self.vectors)
        with open(chunks_file, "w", encoding="utf-8") as f:
            json.dump(self.chunks, f, indent=2)
        joblib.dump(self.embedder, embedder_file)

        print(f"Vector Store successfully persisted to: {out_path.resolve()}")

    @classmethod
    def load(cls, load_dir: str = "data/vector_store"):
        """Loads a persisted vector store from disk."""
        path = Path(load_dir)
        vectors_file = path / "vectors.npy"
        chunks_file = path / "chunks_metadata.json"
        embedder_file = path / "embedder.pkl"

        if not (vectors_file.exists() and chunks_file.exists() and embedder_file.exists()):
            raise FileNotFoundError(f"Missing vector store artifacts in: {load_dir}")

        store = cls()
        store.vectors = np.load(vectors_file)
        with open(chunks_file, "r", encoding="utf-8") as f:
            store.chunks = json.load(f)
        store.embedder = joblib.load(embedder_file)

        return store
