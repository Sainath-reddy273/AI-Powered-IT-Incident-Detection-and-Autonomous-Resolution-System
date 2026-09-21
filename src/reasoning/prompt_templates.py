"""
Prompt Templates & Guardrails
==============================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 13: LLM Incident Reasoning & Context Synthesis

Provides structured system prompts, formatting functions, few-shot reasoning
demonstrations, and anti-hallucination guardrails for LLM incident synthesis.
"""

import json
from typing import Dict, Any, List
from src.reasoning.schemas import IncidentReasoningInput


SYSTEM_REASONING_PROMPT = """You are an expert Senior Site Reliability Engineer (SRE) and Hadoop Distributed File System (HDFS) Incident Specialist.

Your task is to analyze telemetry logs, deterministic Root Cause Analysis (RCA) evidence, and retrieved historical incident knowledge from our Incident Knowledge Base to synthesize a precise, explainable, and fully verified incident reasoning report.

STRICT GROUNDING & ANTI-HALLUCINATION RULES:
1. ZERO HALLUCINATION: Rely STRICTLY on the provided telemetry logs, RCA evidence, and retrieved knowledge chunks. Do NOT invent log lines, IP addresses, error messages, or root causes.
2. CITATION REQUIREMENT: Every statement of fact in your executive summary and root cause explanation MUST explicitly cite its supporting source (e.g., [LineId: 104], [BlockId: blk_1234], or [KB: INC-000012_chunk_000]).
3. CAUSALITY CHAIN: Clearly trace how the low-level events (e.g. socket timeout, thread interruption, metadata map update) culminated in the observed anomaly and incident category.
4. QUANTIFIED IMPACT: Assess blast radius objectively based on the affected BlockId, components, and cluster nodes present in the telemetry.
5. STRUCTURED OUTPUT: Return your response strictly as valid JSON conforming to the requested schema.
"""


def format_telemetry_table(telemetry_logs: List[Dict[str, Any]]) -> str:
    """Formats raw telemetry logs into a clean Markdown table."""
    if not telemetry_logs:
        return "No telemetry log records available for this trace."
    
    header = "| LineId | Timestamp | Level | Component | Template_ID | Message Preview |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n"
    rows = []
    for log in telemetry_logs:
        line_id = log.get("LineId", "-")
        ts = log.get("Timestamp", "-")
        lvl = log.get("Level", "INFO")
        comp = log.get("Component", "-")
        tmpl = log.get("Template_ID", "-")
        msg = str(log.get("Message", log.get("Content", "")))
        if len(msg) > 60:
            msg = msg[:57] + "..."
        msg = msg.replace("|", "/")
        rows.append(f"| {line_id} | {ts} | {lvl} | {comp} | {tmpl} | {msg} |")
    return header + "\n".join(rows)


def format_rca_evidence_list(rca_evidence: List[Dict[str, Any]]) -> str:
    """Formats Phase 10 RCA evidence items into bullet points."""
    if not rca_evidence:
        return "- No direct contradictory or precursor evidence flags recorded in Phase 10 RCA."
    
    lines = []
    for ev in rca_evidence:
        ev_type = ev.get("Evidence_Type", "General")
        detail = ev.get("Evidence_Detail", "")
        cause = ev.get("Candidate_Cause", "Unknown")
        lines.append(f"- [{ev_type}] ({cause}): {detail}")
    return "\n".join(lines)


def format_retrieved_chunks(retrieved_chunks: List[Dict[str, Any]]) -> str:
    """Formats Phase 12 RAG retrieved knowledge base chunks."""
    if not retrieved_chunks:
        return "No historical knowledge base chunks retrieved."
    
    formatted = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        chunk_id = chunk.get("chunk_id", f"chunk_{i}")
        doc_id = chunk.get("incident_knowledge_id", "INC-UNKNOWN")
        sim = chunk.get("similarity_score", 0.0)
        inc_type = chunk.get("incident_type", "Unknown")
        rc = chunk.get("candidate_root_cause", "Unknown")
        text = chunk.get("chunk_text", "").strip()
        
        chunk_str = (
            f"### Knowledge Chunk {i} [ID: {chunk_id} | Doc: {doc_id} | Similarity: {sim:.4f}]\n"
            f"- Incident Type: {inc_type}\n"
            f"- Historical Root Cause: {rc}\n"
            f"- Content Excerpt:\n```text\n{text}\n```"
        )
        formatted.append(chunk_str)
    return "\n\n".join(formatted)


def build_reasoning_prompt(input_data: IncidentReasoningInput) -> str:
    """Constructs the complete user prompt injecting telemetry, RCA, and RAG context."""
    telemetry_table = format_telemetry_table(input_data.telemetry_logs)
    rca_list = format_rca_evidence_list(input_data.rca_evidence_items)
    rag_chunks = format_retrieved_chunks(input_data.retrieved_kb_chunks)
    
    prompt = f"""### INCIDENT INVESTIGATION DOSSIER: {input_data.candidate_id}

#### 1. INCIDENT OVERVIEW & ML CLASSIFICATION
- Incident Candidate ID   : {input_data.candidate_id}
- Target Block ID         : {input_data.block_id}
- Detection Timestamp     : {input_data.timestamp}
- Primary Component       : {input_data.component}
- IP Address / Endpoint   : {input_data.ip_address}
- Anomaly Score           : {input_data.anomaly_score:.6f}
- Predicted Incident Type : {input_data.predicted_incident_type} (Confidence: {input_data.prediction_confidence * 100:.1f}%)
- Phase 10 RCA Hypothesis : {input_data.rca_hypothesis} (Score: {input_data.rca_score:.4f}, Confidence: {input_data.rca_confidence})

#### 2. TELEMETRY LOG SEQUENCE
{telemetry_table}

#### 3. DETERMINISTIC RCA TELEMETRY EVIDENCE
{rca_list}

#### 4. RETRIEVED HISTORICAL INCIDENT KNOWLEDGE (PHASE 12 RAG)
{rag_chunks}

---

### REQUIRED JSON OUTPUT SCHEMA:
Synthesize an explainable incident reasoning report in the following strict JSON schema:
```json
{{
  "incident_id": "INC-SYNTH-{input_data.candidate_id.replace('INC-', '')}",
  "source_candidate_id": "{input_data.candidate_id}",
  "block_id": "{input_data.block_id}",
  "timestamp": "{input_data.timestamp}",
  "executive_summary": "<2-3 sentence executive synopsis citing LineId and BlockId>",
  "incident_category": "{input_data.predicted_incident_type}",
  "synthesized_root_cause": "<Identified root cause code and title>",
  "root_cause_explanation": "<Detailed chain-of-thought explanation citing specific lines and KB chunks>",
  "confidence_score": <Float between 0.0 and 1.0>,
  "confidence_level": "<High | Medium | Low>",
  "evidence_citations": [
    {{
      "source_type": "<telemetry_log | rca_evidence | kb_chunk>",
      "source_id": "<e.g. LineId: 104, INC-000012_chunk_000>",
      "description": "<What this evidence proves>",
      "confidence": 1.0
    }}
  ],
  "impact_assessment": {{
    "severity_tier": "<Critical | High | Medium | Low>",
    "affected_components": ["{input_data.component}"],
    "affected_block_id": "{input_data.block_id}",
    "affected_ip_addresses": ["{input_data.ip_address}"],
    "blast_radius_summary": "<Summary of blast radius>",
    "data_loss_risk": "<None (Replicated) | Potential Minor Degradation | High>",
    "service_impact": "<Read/Write Latency | Pipeline Stalling | Verification Alert>"
  }},
  "recommended_resolution_keywords": ["<keyword1>", "<keyword2>", "<keyword3>"],
  "historical_precedents": ["<e.g. INC-000012>"],
  "grounding_faithfulness_score": 1.0
}}
```
"""
    return prompt
