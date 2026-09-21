"""
Remediation Schemas & Data Models
==================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 14: Resolution Recommendation Engine

Defines data models for:
- Executable Action Steps & CLI Command Templates
- Rollback Procedures & Failure Recovery
- Structured Remediation Playbooks
- Incident Resolution Recommendations
- Safety Evaluation Metrics & Risk Tiers
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
import json


@dataclass
class ActionStep:
    """A single executable action step within a remediation playbook."""
    step_number: int
    name: str
    command_template: str
    description: str
    target_daemon: str
    estimated_duration_sec: int = 15
    is_destructive: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RollbackProcedure:
    """Deterministic rollback procedure executed if post-remediation verification fails."""
    rollback_id: str
    description: str
    rollback_commands: List[str]
    verification_query: str
    max_rollback_time_sec: int = 30

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RemediationPlaybook:
    """An authoritative, verified operational runbook for mitigating specific HDFS incidents."""
    playbook_id: str
    name: str
    target_incident_category: str
    target_root_causes: List[str]
    severity_scope: List[str]
    risk_level: str                         # 'Low', 'Medium', 'High', 'Critical'
    execution_type: str                     # 'Automated_Candidate', 'Manual_Approval_Required', 'Advisory_Only'
    prerequisites: List[str]
    action_steps: List[ActionStep]
    rollback_procedure: RollbackProcedure
    verification_step: str
    estimated_recovery_time_sec: int
    keywords: List[str]

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["action_steps"] = [s.to_dict() if isinstance(s, ActionStep) else s for s in self.action_steps]
        if isinstance(self.rollback_procedure, RollbackProcedure):
            d["rollback_procedure"] = self.rollback_procedure.to_dict()
        return d


@dataclass
class ResolutionRecommendation:
    """The complete, ranked resolution recommendation tailored to an active incident dossier."""
    recommendation_id: str
    incident_id: str
    source_candidate_id: str
    block_id: str
    incident_category: str
    synthesized_root_cause: str
    primary_playbook_id: str
    primary_playbook_name: str
    match_score: float
    secondary_playbook_id: Optional[str]
    secondary_playbook_name: Optional[str]
    risk_level: str
    execution_tier: str
    action_commands: List[str]
    rollback_commands: List[str]
    safety_preconditions: List[str]
    automated_execution_eligible: bool
    estimated_recovery_time_sec: int
    recommendation_timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def validate_schema(self) -> List[str]:
        """Validates that all mandatory fields are present and consistent."""
        errors = []
        if not self.recommendation_id:
            errors.append("Missing 'recommendation_id'")
        if not self.incident_id:
            errors.append("Missing 'incident_id'")
        if not self.primary_playbook_id:
            errors.append("Missing 'primary_playbook_id'")
        if not (0.0 <= self.match_score <= 1.0):
            errors.append(f"Invalid match score: {self.match_score}")
        if not self.action_commands:
            errors.append("No actionable remediation commands generated")
        if not self.rollback_commands:
            errors.append("No rollback commands specified")
        return errors
