"""
Remediation Evaluator & Quality Benchmarking
=============================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 14: Resolution Recommendation Engine

Evaluates resolution recommendations on:
- Playbook Catalog Coverage Rate (100% target)
- Multi-Factor Match Score Quality & Distribution
- Safety Policy Compliance (Zero un-gated Critical incidents)
- Execution Tier & Risk Level Distributions
"""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
from src.remediation.schemas import ResolutionRecommendation


def evaluate_recommendation_suite(
    recommendations: List[ResolutionRecommendation],
    raw_incidents: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Runs comprehensive quality, coverage, safety, and policy compliance benchmarks.
    """
    total = len(recommendations)
    if total == 0:
        return {"error": "No recommendations provided for evaluation"}

    valid_schema_count = 0
    match_scores = []
    playbook_dist: Dict[str, int] = {}
    tier_dist: Dict[str, int] = {}
    risk_dist: Dict[str, int] = {}
    safety_violations = 0

    # Build lookup of incident severity
    inc_severity_map = {}
    for inc in raw_incidents:
        iid = inc.get("incident_id", inc.get("Incident_ID", ""))
        impact = inc.get("impact_assessment", {})
        if isinstance(impact, dict):
            sev = impact.get("severity_tier", "Medium")
        else:
            sev = inc.get("Severity_Tier", "Medium")
        inc_severity_map[iid] = sev

    for rec in recommendations:
        # 1. Schema Validation
        errs = rec.validate_schema()
        if not errs:
            valid_schema_count += 1

        match_scores.append(rec.match_score)

        # 2. Distributions
        pb_id = rec.primary_playbook_id
        playbook_dist[pb_id] = playbook_dist.get(pb_id, 0) + 1

        tier = rec.execution_tier
        tier_dist[tier] = tier_dist.get(tier, 0) + 1

        risk = rec.risk_level
        risk_dist[risk] = risk_dist.get(risk, 0) + 1

        # 3. Safety Policy Audit
        incident_sev = inc_severity_map.get(rec.incident_id, "Medium")
        # Critical severity or High risk must NEVER be marked automated_execution_eligible
        if (incident_sev == "Critical" or rec.risk_level in ["High", "Critical"]) and rec.automated_execution_eligible:
            safety_violations += 1

    coverage_rate = valid_schema_count / total
    avg_match = float(np.mean(match_scores)) if match_scores else 0.0
    min_match = float(np.min(match_scores)) if match_scores else 0.0
    max_match = float(np.max(match_scores)) if match_scores else 0.0
    safety_compliance = (total - safety_violations) / total

    return {
        "Total_Recommendations_Evaluated": total,
        "Playbook_Coverage_Rate": coverage_rate,
        "Avg_Match_Score": avg_match,
        "Min_Match_Score": min_match,
        "Max_Match_Score": max_match,
        "Safety_Policy_Compliance": safety_compliance,
        "Safety_Violations_Detected": safety_violations,
        "Playbook_Distribution": playbook_dist,
        "Execution_Tier_Distribution": tier_dist,
        "Risk_Level_Distribution": risk_dist,
    }
