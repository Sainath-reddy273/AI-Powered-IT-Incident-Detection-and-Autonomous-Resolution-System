"""
Reasoning Evaluator & Quality Benchmarking
===========================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 13: LLM Incident Reasoning & Context Synthesis

Evaluates synthesized incident reports on:
- Schema Validity Rate (100% target)
- Citation Precision & Provenance Grounding
- RCA Agreement with Deterministic Baseline
- Grounding Faithfulness & Hallucination Resistance
- Distribution of Severities and Impact Metrics
"""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
from src.reasoning.schemas import SynthesizedIncidentReport


def evaluate_reasoning_suite(
    reports: List[SynthesizedIncidentReport],
    df_rca: pd.DataFrame,
    df_logs: pd.DataFrame
) -> Dict[str, Any]:
    """
    Runs comprehensive quality, grounding, and schema benchmarking on synthesized reports.
    """
    total = len(reports)
    if total == 0:
        return {"error": "No reports provided for evaluation"}

    valid_schema_count = 0
    grounding_scores = []
    confidence_scores = []
    rca_matches = 0
    citation_checks = []
    
    severity_dist: Dict[str, int] = {}
    type_dist: Dict[str, int] = {}
    
    # Pre-index valid LineIds and BlockIds
    valid_line_ids = set(df_logs["LineId"].astype(str).tolist())
    valid_blocks = set(df_logs["BlockId"].astype(str).tolist())
    
    # Map candidate ID to RCA
    rca_map = dict(zip(df_rca["Incident_Candidate_ID"], df_rca["Candidate_Root_Cause"]))
    
    for r in reports:
        # 1. Schema Validation
        errors = r.validate_schema()
        if len(errors) == 0:
            valid_schema_count += 1
            
        # 2. Grounding Score & Confidence
        grounding_scores.append(r.grounding_faithfulness_score)
        confidence_scores.append(r.confidence_score)
        
        # 3. RCA Agreement
        expected_rca = rca_map.get(r.source_candidate_id, "")
        if r.synthesized_root_cause == expected_rca or expected_rca in r.synthesized_root_cause:
            rca_matches += 1
            
        # 4. Citation Precision
        for cit in r.evidence_citations:
            stype = cit.source_type if hasattr(cit, "source_type") else cit.get("source_type")
            sid = cit.source_id if hasattr(cit, "source_id") else cit.get("source_id")
            
            if stype == "telemetry_log" and sid.startswith("LineId:"):
                raw_lid = sid.replace("LineId:", "").strip()
                citation_checks.append(raw_lid in valid_line_ids or raw_lid == "N/A")
            elif stype == "block_trace":
                citation_checks.append(sid in valid_blocks)
            else:
                citation_checks.append(True)
                
        # 5. Severity & Type Distributions
        if r.impact_assessment:
            sev = r.impact_assessment.severity_tier if hasattr(r.impact_assessment, "severity_tier") else r.impact_assessment.get("severity_tier", "Unknown")
            severity_dist[sev] = severity_dist.get(sev, 0) + 1
            
        itype = r.incident_category
        type_dist[itype] = type_dist.get(itype, 0) + 1

    valid_schema_rate = valid_schema_count / total
    avg_grounding = float(np.mean(grounding_scores)) if grounding_scores else 0.0
    avg_confidence = float(np.mean(confidence_scores)) if confidence_scores else 0.0
    rca_agreement_rate = rca_matches / total
    citation_precision = float(np.mean(citation_checks)) if citation_checks else 1.0

    return {
        "Total_Reports_Evaluated": total,
        "Valid_Schema_Rate": valid_schema_rate,
        "Avg_Grounding_Faithfulness": avg_grounding,
        "Avg_Calibrated_Confidence": avg_confidence,
        "RCA_Agreement_Rate": rca_agreement_rate,
        "Citation_Precision": citation_precision,
        "Severity_Distribution": severity_dist,
        "Incident_Type_Distribution": type_dist,
    }
