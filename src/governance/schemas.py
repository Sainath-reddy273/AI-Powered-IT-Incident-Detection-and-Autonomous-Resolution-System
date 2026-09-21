"""
Pydantic Schemas for Multi-Tenant Federation, Global SLOs & Compliance
=====================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 24: Multi-Tenant Federation, Global SLOs & Compliance
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class TenantRegion(str, Enum):
    US_EAST = "US_EAST_1"
    EU_WEST = "EU_WEST_1"
    APAC = "APAC_SOUTH_1"


class SLOBudgetStatus(str, Enum):
    HEALTHY = "HEALTHY"
    ELEVATED_BURN = "ELEVATED_BURN"
    FAST_BURN_ALERT = "FAST_BURN_ALERT"
    EXHAUSTED = "EXHAUSTED"


class TenantCluster(BaseModel):
    cluster_id: str
    tenant_id: str
    region: TenantRegion
    total_nodes: int
    active_incidents: int
    availability_sla_pct: float = 99.99


class SLOBudgetMetric(BaseModel):
    metric_name: str
    target_slo_pct: float
    current_slo_pct: float
    error_budget_total_sec: float
    error_budget_remaining_sec: float
    error_budget_consumed_pct: float
    burn_rate_1h: float
    burn_rate_6h: float
    status: SLOBudgetStatus


class CryptographicAuditBlock(BaseModel):
    block_index: int
    timestamp: str
    event_type: str  # 'INCIDENT_DETECTED', 'SWARM_CONSENSUS', 'OPERATOR_APPROVAL', 'REMEDIATION_EXECUTED'
    incident_id: str
    operator_or_agent: str
    action_payload_hash: str
    previous_block_hash: str
    current_block_hash: str
    is_signature_valid: bool = True


class GovernanceSuiteReport(BaseModel):
    report_id: str
    timestamp: str
    total_tenants_federated: int
    monitored_clusters: List[TenantCluster]
    slo_metrics: List[SLOBudgetMetric]
    total_audit_blocks_linked: int
    cryptographic_chain_verified: bool
    compliance_frameworks: List[str] = Field(default_factory=lambda: ["SOC-2 Type II", "ISO-27001", "HIPAA Security Rule"])
    overall_compliance_certified: bool = True
    audit_chain: List[CryptographicAuditBlock]
