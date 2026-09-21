"""
Pydantic Schemas for Automated Incident Post-Mortem & Executive ROI
==================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 25: Automated Post-Mortem Generator & Capstone Milestone
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class IncidentTimelineEntry(BaseModel):
    timestamp_offset_sec: float
    phase_name: str
    event_description: str
    component_or_actor: str


class ActionItem(BaseModel):
    item_id: str
    priority: str  # 'P0_CRITICAL', 'P1_HIGH', 'P2_MEDIUM'
    description: str
    owner: str
    status: str  # 'COMPLETED', 'SCHEDULED'


class IncidentPostMortem(BaseModel):
    post_mortem_id: str
    incident_id: str
    block_id: str
    incident_category: str
    severity: str
    root_cause_summary: str
    detection_method: str
    time_to_detect_ms: float
    mean_time_to_remediate_sec: float
    playbook_executed: str
    autonomous_resolution_status: str
    timeline: List[IncidentTimelineEntry]
    action_items: List[ActionItem]
    cryptographic_audit_hash: str
    executive_summary: str


class ExecutiveROIReport(BaseModel):
    total_incidents_handled: int
    baseline_manual_mttr_hours: float = 4.5
    autonomous_mttr_seconds: float = 34.18
    mttr_reduction_pct: float
    total_engineering_hours_saved: float
    estimated_cost_savings_usd: float
    proactive_incident_avoidance_rate_pct: float
    overall_system_resilience_score: float
    slo_availability_achieved_pct: float


class CapstoneSuiteReport(BaseModel):
    report_id: str
    timestamp: str
    total_phases_operational: int = 25
    executive_roi: ExecutiveROIReport
    total_post_mortems_generated: int
    sample_post_mortems: List[IncidentPostMortem]
    system_readiness_verdict: str
