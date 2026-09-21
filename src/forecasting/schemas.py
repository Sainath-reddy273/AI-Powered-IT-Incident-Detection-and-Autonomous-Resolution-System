"""
Pydantic Schemas for Predictive Failure Forecasting & Proactive Prevention
========================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 23: Predictive Failure Forecasting & Prevention
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class FailureRiskChannel(str, Enum):
    SOCKET_DEGRADATION = "SOCKET_DEGRADATION"
    REPLICA_UNDER_REPLICATION = "REPLICA_UNDER_REPLICATION"
    HEAP_MEMORY_SATURATION = "HEAP_MEMORY_SATURATION"
    THREAD_POOL_EXHAUSTION = "THREAD_POOL_EXHAUSTION"


class PreFailureHazardWarning(BaseModel):
    warning_id: str
    target_block_or_node: str
    risk_channel: FailureRiskChannel
    hazard_probability: float = Field(..., ge=0.0, le=1.0)
    estimated_lead_time_min: float = Field(..., description="Estimated minutes until incident occurrence")
    leading_indicators: List[str] = Field(default_factory=list)
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class ProactiveActionPlan(BaseModel):
    action_id: str
    warning_id: str
    action_type: str
    preventive_commands: List[str]
    execution_window_min: float
    expected_risk_reduction_pct: float
    status: str  # 'EXECUTED_SUCCESS', 'PREVENTED_OUTAGE'


class ProactivePreventionSuiteReport(BaseModel):
    suite_id: str
    timestamp: str
    total_sequences_analyzed: int
    hazard_warnings_emitted: int
    proactive_actions_executed: int
    incidents_successfully_avoided: int
    incident_avoidance_rate_pct: float
    average_lead_time_minutes: float
    total_downtime_prevented_minutes: float
    hazard_warnings: List[PreFailureHazardWarning]
    proactive_actions: List[ProactiveActionPlan]
