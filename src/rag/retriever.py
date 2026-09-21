"""
Retriever Module
================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from typing import List, Dict, Any, Optional
try:
    from src.rag.vector_store import LocalVectorStore
except ImportError:
    from .vector_store import LocalVectorStore


class IncidentRetriever:
    """
    High-level incident knowledge retriever providing semantic similarity lookup,
    structured incident query construction, and metadata-guided filtering.
    """
    def __init__(self, vector_store: LocalVectorStore, default_top_k: int = 5):
        self.vector_store = vector_store
        self.default_top_k = default_top_k

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Retrieves top-k relevant knowledge chunks with similarity scores and full source provenance."""
        k = top_k if top_k is not None else self.default_top_k
        return self.vector_store.search(query=query, top_k=k, filters=filters)

    def retrieve_for_incident(
        self,
        incident_type: str,
        affected_component: str,
        observed_symptoms: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Constructs a rich contextual incident query and retrieves similar historical records."""
        query = (
            f"Incident Type: {incident_type}. "
            f"Affected Component: {affected_component}. "
            f"Symptoms: {observed_symptoms}."
        )
        return self.retrieve(query=query, top_k=top_k)
