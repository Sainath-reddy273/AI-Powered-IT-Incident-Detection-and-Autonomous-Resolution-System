"""
Document Chunker Module
=======================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from typing import List, Dict, Any


def chunk_document(doc: Dict[str, Any], chunk_size: int = 500, chunk_overlap: int = 100) -> List[Dict[str, Any]]:
    """
    Splits a document into overlapping character chunks while preserving section boundaries and full metadata.
    """
    text = doc["text"]
    doc_id = doc["document_id"]
    
    if len(text) <= chunk_size:
        return [{
            "chunk_id": f"{doc_id}_chunk_000",
            "chunk_index": 0,
            "document_id": doc_id,
            "incident_knowledge_id": doc["incident_knowledge_id"],
            "text": text,
            "char_length": len(text),
            "word_count": len(text.split()),
            "source_path": doc["source_path"],
            "incident_type": doc["incident_type"],
            "candidate_root_cause": doc["candidate_root_cause"],
            "affected_component": doc["affected_component"],
            "primary_template": doc["primary_template"],
            "affected_block": doc["affected_block"],
            "target_ip": doc["target_ip"],
            "confidence_tier": doc["confidence_tier"],
            "root_cause_confidence": doc["root_cause_confidence"],
            "knowledge_status": doc["knowledge_status"],
            "timestamp": doc["timestamp"]
        }]

    chunks = []
    start = 0
    chunk_idx = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        
        # If not at the very end of the document, try to break on a newline or period
        if end < len(text):
            newline_pos = text.rfind("\n", start, end)
            if newline_pos > start + (chunk_size // 2):
                end = newline_pos + 1
            else:
                period_pos = text.rfind(". ", start, end)
                if period_pos > start + (chunk_size // 2):
                    end = period_pos + 2

        chunk_str = text[start:end].strip()
        if chunk_str:
            chunks.append({
                "chunk_id": f"{doc_id}_chunk_{chunk_idx:03d}",
                "chunk_index": chunk_idx,
                "document_id": doc_id,
                "incident_knowledge_id": doc["incident_knowledge_id"],
                "text": chunk_str,
                "char_length": len(chunk_str),
                "word_count": len(chunk_str.split()),
                "source_path": doc["source_path"],
                "incident_type": doc["incident_type"],
                "candidate_root_cause": doc["candidate_root_cause"],
                "affected_component": doc["affected_component"],
                "primary_template": doc["primary_template"],
                "affected_block": doc["affected_block"],
                "target_ip": doc["target_ip"],
                "confidence_tier": doc["confidence_tier"],
                "root_cause_confidence": doc["root_cause_confidence"],
                "knowledge_status": doc["knowledge_status"],
                "timestamp": doc["timestamp"]
            })
            chunk_idx += 1

        if end >= len(text):
            break
        start = max(end - chunk_overlap, start + 1)

    return chunks


def chunk_all_documents(documents: List[Dict[str, Any]], chunk_size: int = 500, chunk_overlap: int = 100) -> List[Dict[str, Any]]:
    """Chunks a list of documents and returns a flattened list of all chunk records."""
    all_chunks = []
    for doc in documents:
        chunks = chunk_document(doc, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        all_chunks.extend(chunks)
    return all_chunks
