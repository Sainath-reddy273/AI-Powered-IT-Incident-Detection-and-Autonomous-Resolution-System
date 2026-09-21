"""
Autonomous Agent Schemas & Data Models
=======================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 15: Autonomous Remediation & Agentic Execution

Defines data models for:
- Step-Level Execution Logs & Command Telemetry
- Automated Rollback Execution & Verification
- Comprehensive Remediation Lifecycle Records
- Agentic MTTR & Reliability Evaluation Metrics
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
import json


@dataclass
class StepExecutionResult:
    """Detailed telemetry from executing an individual remediation action step."""
    step_number: int
    command: str
    exit_code: int
    execution_duration_sec: float
    stdout: str
    stderr: str
    status: str                         # 'SUCCESS', 'FAILED', 'SKIPPED'

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RollbackExecutionResult:
    """Telemetry from executing an emergency rollback recovery sequence."""
    rollback_id: str
    triggered: bool
    trigger_reason: str
    commands_executed: List[str]
    rollback_status: str                # 'SUCCESS', 'FAILED', 'NOT_TRIGGERED'
    verification_passed: bool
    duration_sec: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RemediationExecutionRecord:
    """Full end-to-end execution record for an incident remediation lifecycle."""
    execution_id: str
    recommendation_id: str
    incident_id: str
    block_id: str
    incident_category: str
    playbook_id: str
    execution_tier: str
    approval_status: str                # 'AUTO_APPROVED', 'OPERATOR_APPROVED', 'REJECTED'
    overall_status: str                 # 'RESOLVED', 'FAILED_ROLLED_BACK', 'APPROVAL_REJECTED'
    step_results: List[StepExecutionResult] = field(default_factory=list)
    post_verification_passed: bool = True
    rollback_result: Optional[RollbackExecutionResult] = None
    mttr_seconds: float = 0.0
    execution_timestamp: str = ""

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["step_results"] = [s.to_dict() if isinstance(s, StepExecutionResult) else s for s in self.step_results]
        if isinstance(self.rollback_result, RollbackExecutionResult):
            d["rollback_result"] = self.rollback_result.to_dict()
        return d

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def validate_schema(self) -> List[str]:
        """Validates that all mandatory execution telemetry fields are present."""
        errors = []
        if not self.execution_id:
            errors.append("Missing 'execution_id'")
        if not self.incident_id:
            errors.append("Missing 'incident_id'")
        if not self.overall_status:
            errors.append("Missing 'overall_status'")
        if self.mttr_seconds <= 0:
            errors.append(f"Invalid MTTR: {self.mttr_seconds}")
        return errors
