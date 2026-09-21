"""
Pydantic Schemas for Chaos Engineering & System Resilience Testing Harness
========================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 19: Chaos Engineering & System Resilience Testing
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class ChaosScenarioType(str, Enum):
    NETWORK_PARTITION = "NETWORK_PARTITION"
    STORAGE_CORRUPTION = "STORAGE_CORRUPTION"
    JVM_MEMORY_PRESSURE = "JVM_MEMORY_PRESSURE"
    CASCADING_FAILOVER = "CASCADING_FAILOVER"
    BYZANTINE_TELEMETRY = "BYZANTINE_TELEMETRY"


class ChaosFaultConfig(BaseModel):
    scenario_id: str = Field(..., description="Unique scenario identifier (e.g., CHAOS-SCN-01)")
    scenario_type: ChaosScenarioType = Field(..., description="Category of failure injected")
    name: str = Field(..., description="Human-readable title of chaos experiment")
    description: str = Field(..., description="Detailed description of distributed failure mechanism")
    fault_injection_rate: float = Field(0.20, description="Percentage of events/components perturbed (0.0 - 1.0)")
    target_components: List[str] = Field(default_factory=lambda: ["DataNode", "PacketResponder", "BlockReceiver"])
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Scenario-specific tunable knobs")


class ScenarioExecutionResult(BaseModel):
    scenario_id: str
    scenario_type: str
    name: str
    total_events_injected: int
    corrupted_or_faulty_events: int
    anomalies_detected: int
    incidents_triggered: int
    time_to_detect_ms: float = Field(..., description="Time to first alert detection (TTD)")
    containment_rate_pct: float = Field(..., description="Fault containment rate percentage")
    remediation_success_rate_pct: float = Field(..., description="Autonomous remediation success rate")
    mean_time_to_remediate_sec: float = Field(..., description="Mean Time to Remediate (MTTR)")
    degradation_factor: float = Field(..., description="Performance latency degradation factor relative to baseline")
    resilience_score: float = Field(..., description="Calculated resilience score from 0.0 to 100.0")
    status: str = Field(..., description="RESILIENT, DEGRADED, or VULNERABLE")
    remediation_actions_taken: List[str] = Field(default_factory=list)


class ChaosTestSuiteReport(BaseModel):
    suite_id: str
    timestamp: str
    overall_system_resilience_score: float
    overall_system_grade: str
    total_scenarios_tested: int
    scenarios_passed: int
    scenario_results: List[ScenarioExecutionResult]
    average_ttd_ms: float
    average_mttr_sec: float
    fault_containment_rate_pct: float
