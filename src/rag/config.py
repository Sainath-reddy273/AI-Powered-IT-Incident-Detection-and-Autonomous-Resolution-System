"""
RAG Configuration Module
========================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from dataclasses import dataclass, asdict
from pathlib import Path
import json


@dataclass
class RAGConfig:
    chunk_size: int = 500
    chunk_overlap: int = 100
    top_k: int = 5
    embedding_model: str = "lsa_dense_128"
    embedding_dim: int = 128
    vector_store_type: str = "local_dense_vector_store"
    distance_metric: str = "cosine"
    knowledge_dir: str = "data/knowledge_base"
    vector_store_dir: str = "data/vector_store"
    reports_dir: str = "data/reports"

    def to_dict(self):
        return asdict(self)

    def save(self, output_path: str):
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=4)

    @classmethod
    def load(cls, config_path: str):
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)
