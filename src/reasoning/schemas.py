"""
Reasoning Schemas & Data Models
================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 13: LLM Incident Reasoning & Context Synthesis

Defines typed data models for:
- Evidence Citations (telemetry line links, KB chunk citations)
- Impact Assessments (severity, blast radius, affected nodes)
- Incident Reasoning Inputs (joined telemetry, RCA evidence, RAG chunks)
- Synthesized Incident Reports (complete structured reasoning output)
- Evaluation Metrics (grounding faithfulness, citation precision)
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
import json


@dataclass
class EvidenceCitation:
    """Represents a specific, verifiable citation to telemetry logs or knowledge base records."""
    source_type: str  # 'telemetry_log', 'rca_evidence', 'kb_chunk', 'block_trace'
    source_id: str    # e.g., 'LineId:42', 'INC-000012', 'INC-000012_chunk_001', 'blk_1234'
    description: str
    confidence: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ImpactAssessment:
    """Quantified operational impact and system blast radius."""
    severity_tier: str          # 'Critical', 'High', 'Medium', 'Low'
    affected_components: List[str]
    affected_block_id: str
    affected_ip_addresses: List[str]
    blast_radius_summary: str
    data_loss_risk: str         # 'None (Replicated)', 'Potential Minor Degradation', 'High'
    service_impact: str         # 'Read/Write Latency', 'Pipeline Stalling', 'Verification Alert'

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class IncidentReasoningInput:
    """Aggregated input context passed to the reasoning synthesis engine."""
    candidate_id: str
    block_id: str
    timestamp: str
    component: str
    ip_address: str
    anomaly_score: float
    predicted_incident_type: str
    prediction_confidence: float
    rca_hypothesis: str
    rca_score: float
    rca_confidence: str
    telemetry_logs: List[Dict[str, Any]]
    rca_evidence_items: List[Dict[str, Any]]
    retrieved_kb_chunks: List[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class SynthesizedIncidentReport:
    """Structured, verified incident reasoning synthesis output."""
    incident_id: str                        # e.g. 'INC-SYNTH-0001'
    source_candidate_id: str                # e.g. 'INC-0001'
    block_id: str                           # e.g. 'blk_38865049064139660'
    timestamp: str                          # ISO / formatted detection timestamp
    executive_summary: str                  # 2-3 sentence executive synopsis
    incident_category: str                  # Domain classification
    synthesized_root_cause: str             # Synthesized root cause title/code
    root_cause_explanation: str             # Chain-of-thought grounding explanation
    confidence_score: float                 # Calibrated confidence 0.0 to 1.0
    confidence_level: str                   # 'High', 'Medium', 'Low'
    evidence_citations: List[EvidenceCitation] = field(default_factory=list)
    impact_assessment: Optional[ImpactAssessment] = None
    recommended_resolution_keywords: List[str] = field(default_factory=list)
    historical_precedents: List[str] = field(default_factory=list)
    grounding_faithfulness_score: float = 1.0
    synthesis_engine: str = "DeterministicSemanticSynthesizer"
    generation_timestamp: str = ""

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["evidence_citations"] = [c.to_dict() if isinstance(c, EvidenceCitation) else c for c in self.evidence_citations]
        if isinstance(self.impact_assessment, ImpactAssessment):
            d["impact_assessment"] = self.impact_assessment.to_dict()
        return d

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def validate_schema(self) -> List[str]:
        """Validates that all mandatory fields are present, valid, and grounded."""
        errors = []
        if not self.incident_id:
            errors.append("Missing 'incident_id'")
        if not self.source_candidate_id:
            errors.append("Missing 'source_candidate_id'")
        if not self.block_id or not self.block_id.startswith("blk_"):
            errors.append(f"Invalid 'block_id': {self.block_id}")
        if not self.executive_summary or len(self.executive_summary.strip()) < 20:
            errors.append("Executive summary is too short or missing")
        if not self.synthesized_root_cause:
            errors.append("Missing 'synthesized_root_cause'")
        if not self.root_cause_explanation or len(self.root_cause_explanation.strip()) < 30:
            errors.append("Root cause explanation is too short or missing")
        if not (0.0 <= self.confidence_score <= 1.0):
            errors.append(f"Invalid confidence score: {self.confidence_score}")
        if not self.evidence_citations:
            errors.append("Report contains zero evidence citations (Grounding Violation)")
        return errors
