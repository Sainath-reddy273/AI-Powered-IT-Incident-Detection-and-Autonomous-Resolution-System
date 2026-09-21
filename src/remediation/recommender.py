"""
Resolution Recommender & Safety Gate Engine
============================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 14: Resolution Recommendation Engine

Matches active incident dossiers to optimal remediation playbooks, evaluates
safety gates and operational risk, and parameterizes executable action commands.
"""

import datetime
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import pandas as pd
import numpy as np

from src.remediation.schemas import (
    RemediationPlaybook,
    ResolutionRecommendation,
)
from src.remediation.catalog import PLAYBOOK_CATALOG


class ResolutionMatcher:
    """
    Multi-factor weighted matching algorithm ranking candidate playbooks against an incident dossier.
    """
    def __init__(self, catalog: Optional[List[RemediationPlaybook]] = None):
        self.catalog = catalog or PLAYBOOK_CATALOG

    def score_playbook(self, incident: Dict[str, Any], pb: RemediationPlaybook) -> float:
        """Calculates multi-factor compatibility score between an incident dossier and a playbook."""
        inc_cat = incident.get("incident_category", incident.get("Incident_Category", ""))
        inc_rc = incident.get("synthesized_root_cause", incident.get("Synthesized_Root_Cause", ""))
        inc_kws = incident.get("recommended_resolution_keywords", [])
        if isinstance(inc_kws, str):
            inc_kws = [k.strip() for k in inc_kws.split(",") if k.strip()]
            
        impact = incident.get("impact_assessment", {})
        if isinstance(impact, dict):
            severity = impact.get("severity_tier", "Medium")
        else:
            severity = incident.get("Severity_Tier", "Medium")

        # 1. Root Cause Match (Weight: 40%)
        if any(inc_rc.startswith(rc) or rc in inc_rc for rc in pb.target_root_causes if not rc.startswith("RC-99")):
            s_rc = 1.0
        elif any(rc.startswith("RC-99") for rc in pb.target_root_causes):
            s_rc = 0.70
        else:
            s_rc = 0.20

        # 2. Category Match (Weight: 25%)
        if pb.target_incident_category == inc_cat:
            s_cat = 1.0
        elif pb.target_incident_category == "All":
            s_cat = 0.60
        else:
            s_cat = 0.10

        # 3. Keyword Overlap (Weight: 20%)
        if inc_kws:
            matched_kws = sum(1 for kw in inc_kws if any(kw.lower() in pb_kw.lower() or pb_kw.lower() in kw.lower() for pb_kw in pb.keywords))
            s_kw = min(1.0, matched_kws / max(1, len(inc_kws)))
        else:
            s_kw = 0.50

        # 4. Severity & Risk Alignment (Weight: 15%)
        if severity in pb.severity_scope:
            s_risk = 1.0
        else:
            s_risk = 0.50

        total_score = (0.40 * s_rc) + (0.25 * s_cat) + (0.20 * s_kw) + (0.15 * s_risk)
        return float(np.clip(total_score, 0.0, 1.0))

    def rank_playbooks(self, incident: Dict[str, Any]) -> List[Tuple[RemediationPlaybook, float]]:
        """Ranks all catalog playbooks for a specific incident in descending order of score."""
        scored = [(pb, self.score_playbook(incident, pb)) for pb in self.catalog]
        return sorted(scored, key=lambda x: x[1], reverse=True)


class SafetyEvaluator:
    """
    Evaluates blast radius, operational risk, and automation eligibility.
    """
    @staticmethod
    def evaluate_safety_tier(
        incident: Dict[str, Any],
        playbook: RemediationPlaybook
    ) -> Tuple[str, bool, List[str]]:
        """
        Determines execution tier ('Automated_Candidate', 'Manual_Approval_Required', 'Advisory_Only')
        and evaluates safety preconditions.
        """
        impact = incident.get("impact_assessment", {})
        if isinstance(impact, dict):
            severity = impact.get("severity_tier", "Medium")
        else:
            severity = incident.get("Severity_Tier", "Medium")

        has_destructive_step = any(step.is_destructive for step in playbook.action_steps)
        
        preconditions = list(playbook.prerequisites)
        preconditions.append("Target BlockId verified in NameNode metadata catalog")
        preconditions.append("Cluster Health Status checked via JMX / heartbeat")

        # Critical severity or destructive steps ALWAYS require manual approval gate
        if severity == "Critical" or playbook.risk_level in ["High", "Critical"] or has_destructive_step:
            execution_tier = "Manual_Approval_Required"
            automated_eligible = False
            preconditions.append("Explicit SRE On-Call Operator sign-off required")
        elif playbook.execution_type == "Automated_Candidate" and playbook.risk_level == "Low" and severity in ["Low", "Medium"]:
            execution_tier = "Automated_Candidate"
            automated_eligible = True
            preconditions.append("Automated pre-execution dry-run check passed")
        else:
            execution_tier = "Manual_Approval_Required"
            automated_eligible = False
            preconditions.append("Peer engineer review recommended")

        return execution_tier, automated_eligible, preconditions


class ResolutionRecommender:
    """
    Main Recommendation Engine orchestrating matching, parameterization, and batch generation.
    """
    def __init__(self, catalog: Optional[List[RemediationPlaybook]] = None):
        self.catalog = catalog or PLAYBOOK_CATALOG
        self.matcher = ResolutionMatcher(catalog=self.catalog)
        self.safety_evaluator = SafetyEvaluator()

    def parameterize_commands(self, commands: List[str], block_id: str, ip_address: str) -> List[str]:
        """Substitutes runtime variables into command templates."""
        clean_ip = ip_address if ip_address and ip_address not in ["-", "nan", "None"] else "10.250.0.1"
        parameterized = []
        for cmd in commands:
            c = cmd.replace("{BLOCK_ID}", block_id).replace("{IP}", clean_ip)
            parameterized.append(c)
        return parameterized

    def recommend_for_incident(self, incident: Dict[str, Any]) -> ResolutionRecommendation:
        """Generates a complete resolution recommendation for a single incident."""
        inc_id = incident.get("incident_id", incident.get("Incident_ID", "INC-SYNTH-0000"))
        src_cand = incident.get("source_candidate_id", incident.get("Candidate_ID", "INC-0000"))
        block_id = incident.get("block_id", incident.get("BlockId", "blk_0000"))
        inc_cat = incident.get("incident_category", incident.get("Incident_Category", "Unknown"))
        inc_rc = incident.get("synthesized_root_cause", incident.get("Synthesized_Root_Cause", "Unknown"))
        
        # Extract IP address from impact assessment or default
        impact = incident.get("impact_assessment", {})
        if isinstance(impact, dict):
            ips = impact.get("affected_ip_addresses", ["10.250.0.1"])
            ip_addr = ips[0] if ips else "10.250.0.1"
        else:
            ip_addr = "10.250.0.1"

        # Rank candidate playbooks
        ranked = self.matcher.rank_playbooks(incident)
        primary_pb, primary_score = ranked[0]
        secondary_pb, _ = ranked[1] if len(ranked) > 1 else (None, 0.0)

        # Safety evaluation
        exec_tier, auto_eligible, preconditions = self.safety_evaluator.evaluate_safety_tier(incident, primary_pb)

        # Parameterize action and rollback commands
        action_cmds = [step.command_template for step in primary_pb.action_steps]
        param_actions = self.parameterize_commands(action_cmds, block_id, ip_addr)
        param_rollbacks = self.parameterize_commands(primary_pb.rollback_procedure.rollback_commands, block_id, ip_addr)

        rec_id = f"REC-{inc_id.replace('INC-SYNTH-', '').replace('INC-', '')}"

        return ResolutionRecommendation(
            recommendation_id=rec_id,
            incident_id=inc_id,
            source_candidate_id=src_cand,
            block_id=block_id,
            incident_category=inc_cat,
            synthesized_root_cause=inc_rc,
            primary_playbook_id=primary_pb.playbook_id,
            primary_playbook_name=primary_pb.name,
            match_score=round(primary_score, 4),
            secondary_playbook_id=secondary_pb.playbook_id if secondary_pb else None,
            secondary_playbook_name=secondary_pb.name if secondary_pb else None,
            risk_level=primary_pb.risk_level,
            execution_tier=exec_tier,
            action_commands=param_actions,
            rollback_commands=param_rollbacks,
            safety_preconditions=preconditions,
            automated_execution_eligible=auto_eligible,
            estimated_recovery_time_sec=primary_pb.estimated_recovery_time_sec,
            recommendation_timestamp=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

    def recommend_batch(self, incidents: List[Dict[str, Any]]) -> List[ResolutionRecommendation]:
        """Generates recommendations for all incidents in a batch."""
        return [self.recommend_for_incident(inc) for inc in incidents]
