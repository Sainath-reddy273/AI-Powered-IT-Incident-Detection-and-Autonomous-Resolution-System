"""
Pydantic Schemas for Distributed Multi-Cloud Mesh & Geo-Failover Engine
======================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 26: Multi-Cloud Mesh & Geo-Failover Engine
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class CloudProvider(str, Enum):
    AWS = "AWS"
    GCP = "GCP"
    AZURE = "AZURE"


class RegionHealthStatus(str, Enum):
    PRIMARY_ACTIVE = "PRIMARY_ACTIVE"
    HOT_STANDBY = "HOT_STANDBY"
    DEGRADED = "DEGRADED"
    BLACKOUT_PARTITIONED = "BLACKOUT_PARTITIONED"
    RECOVERING_SYNC = "RECOVERING_SYNC"


class CloudRegionNode(BaseModel):
    region_id: str
    cloud_provider: CloudProvider
    datacenter_location: str
    active_instances: int
    health_status: RegionHealthStatus
    cross_region_rtt_ms: float
    is_traffic_leader: bool = False


class GeoFailoverEvent(BaseModel):
    failover_id: str
    failed_region_id: str
    target_region_id: str
    trigger_reason: str
    detection_latency_ms: float
    traffic_switch_latency_sec: float = Field(..., description="Recovery Time Objective (RTO)")
    data_loss_gap_records: int = Field(0, description="Recovery Point Objective (RPO)")
    failover_status: str  # 'FAILOVER_SUCCESSFUL', 'TRAFFIC_REROUTED'
    anti_entropy_sync_status: str  # 'SYNCHRONIZED', 'PENDING'


class MeshRecoverySuiteReport(BaseModel):
    report_id: str
    timestamp: str
    total_clouds_federated: int
    regions_monitored: List[CloudRegionNode]
    simulated_failure_scenario: str
    failover_event: GeoFailoverEvent
    rto_seconds: float
    rpo_records_lost: int
    resilience_rating: str
    anti_entropy_reconciliation_time_sec: float
