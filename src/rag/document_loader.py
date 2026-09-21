"""
Document Loader Module
======================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from pathlib import Path
import re
import pandas as pd
from typing import List, Dict, Any


def clean_document_text(text: str) -> str:
    """Cleans excess whitespace and carriage returns while preserving technical tokens."""
    # Normalize line breaks
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Replace 3 or more consecutive newlines with 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip leading/trailing spaces per line
    lines = [line.strip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def load_knowledge_documents(knowledge_dir: str = "data/knowledge_base") -> List[Dict[str, Any]]:
    """Loads all 313 incident text documents and merges with metadata from incident_knowledge.csv."""
    kb_path = Path(knowledge_dir)
    incidents_dir = kb_path / "incidents"
    master_csv_path = kb_path / "incident_knowledge.csv"

    if not incidents_dir.exists():
        raise FileNotFoundError(f"Incidents document directory not found: {incidents_dir}")
    if not master_csv_path.exists():
        raise FileNotFoundError(f"Master incident knowledge CSV not found: {master_csv_path}")

    master_df = pd.read_csv(master_csv_path)
    metadata_map = master_df.set_index("Incident_Knowledge_ID").to_dict(orient="index")

    doc_files = sorted(
        path for path in incidents_dir.glob("*.txt")
        if path.is_file()
    )

    documents = []
    for doc_path in doc_files:
        doc_id = doc_path.stem  # e.g., INC-000001
        with open(doc_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        cleaned_text = clean_document_text(raw_text)
        meta = metadata_map.get(doc_id, {})

        documents.append({
            "document_id": doc_id,
            "incident_knowledge_id": doc_id,
            "text": cleaned_text,
            "raw_text": raw_text,
            "source_path": f"data/knowledge_base/incidents/{doc_path.name}",
            "char_count": len(cleaned_text),
            "word_count": len(cleaned_text.split()),
            "incident_type": meta.get("Incident_Type", "Unknown"),
            "candidate_root_cause": meta.get("Candidate_Root_Cause", "Unknown"),
            "affected_component": meta.get("Affected_Component", "Unknown"),
            "primary_template": meta.get("Primary_Template", "Unknown"),
            "affected_block": meta.get("Affected_Block", "Unknown"),
            "target_ip": meta.get("Target_IP", "Unknown"),
            "confidence_tier": meta.get("Confidence_Tier", "Unknown"),
            "root_cause_confidence": meta.get("Root_Cause_Confidence", "Unknown"),
            "knowledge_status": meta.get("Knowledge_Status", "hybrid"),
            "timestamp": meta.get("Timestamp", "Unknown")
        })

    return documents
