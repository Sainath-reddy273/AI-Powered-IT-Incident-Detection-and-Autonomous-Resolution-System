"""
FastAPI Request & Response Schemas
==================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 18: Production REST API & Webhook Microservice

Defines strict Pydantic models for API serialization, validation, and documentation.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field("HEALTHY", description="Current service health state")
    service_name: str = Field("AI-Powered IT Incident Detection & Autonomous Resolution System", description="Service name")
    version: str = Field("18.0.0", description="API version")
    active_phases: int = Field(18, description="Number of active verified pipeline phases")
    uptime_seconds: float = Field(..., description="System uptime in seconds")
    total_knowledge_chunks: int = Field(2251, description="Total indexed RAG chunks")
    total_playbooks: int = Field(6, description="Total authoritative remediation playbooks")


class TelemetryIngestRequest(BaseModel):
    line_id: Optional[int] = Field(None, description="Line ID of the log event")
    timestamp: Optional[str] = Field("2008-11-09 20:36:15", description="Log timestamp")
    component: str = Field("dfs.DataNode$PacketResponder", description="Originating daemon component")
    block_id: str = Field("blk_38865049064139660", description="Target HDFS block identifier")
    ip_address: Optional[str] = Field("10.250.0.1", description="Node IP address")
    message: str = Field("PacketResponder 1 for block blk_38865049064139660 terminating", description="Raw log message payload")


class TelemetryIngestResponse(BaseModel):
    event_id: str
    line_id: int
    block_id: str
    template_id: str
    anomaly_score: float
    is_anomaly: bool
    severity_tier: str
    inference_latency_ms: float


class IncidentAnalyzeRequest(BaseModel):
    block_id: str = Field("blk_38865049064139660", description="Target BlockId to investigate")
    component: Optional[str] = Field(None, description="Optional component filter")
    top_k_rag_chunks: Optional[int] = Field(3, description="Number of historical knowledge chunks to retrieve")


class IncidentAnalyzeResponse(BaseModel):
    block_id: str
    detected_category: str
    root_cause_hypothesis: str
    confidence_score: float
    confidence_level: str
    top_rag_matches: List[Dict[str, Any]]
    analysis_latency_ms: float


class DossierResponse(BaseModel):
    incident_id: str
    source_candidate_id: str
    block_id: str
    timestamp: str
    executive_summary: str
    incident_category: str
    synthesized_root_cause: str
    root_cause_explanation: str
    confidence_score: float
    confidence_level: str
    severity_tier: str
    evidence_citations: List[Dict[str, Any]]
    recommended_resolution_keywords: List[str]
    historical_precedents: List[str]


class RemediationExecuteRequest(BaseModel):
    incident_id: str = Field("INC-SYNTH-0001", description="Incident ID to remediate")
    operator_approved: bool = Field(True, description="Human-in-the-loop approval sign-off")
    webhook_url: Optional[str] = Field(None, description="Optional webhook URL for Slack / PagerDuty notification")


class RemediationExecuteResponse(BaseModel):
    execution_id: str
    incident_id: str
    block_id: str
    playbook_id: str
    playbook_name: str
    execution_tier: str
    overall_status: str
    mttr_seconds: float
    executed_commands: List[str]
    post_verification_passed: bool
    webhook_dispatched: bool
    execution_timestamp: str
