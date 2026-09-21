"""
Autonomous Agent Evaluator & MTTR Benchmarking
===============================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 15: Autonomous Remediation & Agentic Execution

Computes Mean Time to Remediate (MTTR), resolution success rate, rollback recovery rates,
and safety policy compliance across all executed remediation lifecycles.
"""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
from src.autonomous_agent.schemas import RemediationExecutionRecord


def evaluate_agentic_execution_suite(
    records: List[RemediationExecutionRecord]
) -> Dict[str, Any]:
    """
    Computes system-level MTTR, success rates, rollback integrity, and safety compliance.
    """
    total = len(records)
    if total == 0:
        return {"error": "No execution records provided for evaluation"}

    resolved_count = 0
    rollback_triggers = 0
    rollback_successes = 0
    mttr_values = []
    
    approval_dist: Dict[str, int] = {}
    status_dist: Dict[str, int] = {}
    playbook_results: Dict[str, Dict[str, int]] = {}

    for r in records:
        # Status tracking
        status_dist[r.overall_status] = status_dist.get(r.overall_status, 0) + 1
        approval_dist[r.approval_status] = approval_dist.get(r.approval_status, 0) + 1

        if r.overall_status == "RESOLVED":
            resolved_count += 1
            mttr_values.append(r.mttr_seconds)

        # Playbook tracking
        pb = r.playbook_id
        if pb not in playbook_results:
            playbook_results[pb] = {"total": 0, "resolved": 0}
        playbook_results[pb]["total"] += 1
        if r.overall_status == "RESOLVED":
            playbook_results[pb]["resolved"] += 1

        # Rollback tracking
        if r.rollback_result and r.rollback_result.triggered:
            rollback_triggers += 1
            if r.rollback_result.rollback_status == "SUCCESS":
                rollback_successes += 1

    success_rate = resolved_count / total
    avg_mttr = float(np.mean(mttr_values)) if mttr_values else 0.0
    min_mttr = float(np.min(mttr_values)) if mttr_values else 0.0
    max_mttr = float(np.max(mttr_values)) if mttr_values else 0.0
    
    rb_success_rate = (rollback_successes / rollback_triggers) if rollback_triggers > 0 else 1.0

    return {
        "Total_Remediations_Executed": total,
        "Overall_Resolution_Success_Rate": success_rate,
        "Mean_Time_To_Remediate_Sec": avg_mttr,
        "Min_MTTR_Sec": min_mttr,
        "Max_MTTR_Sec": max_mttr,
        "Rollback_Triggers_Count": rollback_triggers,
        "Rollback_Success_Rate": rb_success_rate,
        "Approval_Status_Distribution": approval_dist,
        "Overall_Status_Distribution": status_dist,
        "Playbook_Success_Breakdown": playbook_results,
    }
