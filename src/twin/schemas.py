"""
PHASE 28: DIGITAL TWIN CLUSTER SIMULATION SCHEMAS
=================================================
Pydantic data contracts for cluster topology, physics-based node models,
workload profiles, real-time telemetry streaming, and stress benchmarks.
"""

from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class NodeType(str, Enum):
    NAMENODE_PRIMARY = "NAMENODE_PRIMARY"
    NAMENODE_STANDBY = "NAMENODE_STANDBY"
    SPARK_MASTER = "SPARK_MASTER"
    DATANODE = "DATANODE"
    COMPUTE_WORKER = "COMPUTE_WORKER"


class NodeHealthState(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    CRITICAL = "CRITICAL"
    ISOLATED = "ISOLATED"
    RECOVERING = "RECOVERING"


class WorkloadProfile(str, Enum):
    BASELINE_NORMAL = "BASELINE_NORMAL"
    DIURNAL_SPIKE = "DIURNAL_SPIKE"
    SHUFFLE_STORM = "SHUFFLE_STORM"
    MEMORY_LEAK_CASCADE = "MEMORY_LEAK_CASCADE"
    DISK_SATURATION_SPIKE = "DISK_SATURATION_SPIKE"
    AUTONOMOUS_STABILIZED = "AUTONOMOUS_STABILIZED"


class ClusterNode(BaseModel):
    node_id: str = Field(..., description="Unique node hostname (e.g. dn-rack1-01)")
    rack_id: str = Field(..., description="Physical or logical rack identifier")
    node_type: NodeType = Field(..., description="Architectural role of the node")
    cpu_cores: int = Field(default=32, description="Total CPU core count")
    total_ram_gb: float = Field(default=128.0, description="Total physical memory in GB")
    disk_capacity_tb: float = Field(default=8.0, description="Total local storage in TB")
    current_cpu_pct: float = Field(default=15.0, description="Current CPU utilization (0-100%)")
    current_ram_pct: float = Field(default=25.0, description="Current RAM utilization (0-100%)")
    jvm_heap_used_pct: float = Field(default=30.0, description="JVM heap memory usage (0-100%)")
    disk_io_util_pct: float = Field(default=10.0, description="Disk I/O bandwidth usage (0-100%)")
    net_throughput_mbps: float = Field(default=120.0, description="Network throughput in Mbps")
    packet_drop_rate_pct: float = Field(default=0.01, description="Network packet drop rate (0-100%)")
    gc_pause_ms: float = Field(default=12.0, description="JVM Garbage Collection pause duration in ms")
    health_state: NodeHealthState = Field(default=NodeHealthState.HEALTHY, description="Current health status")
    consecutive_degraded_ticks: int = Field(default=0, description="Ticks spent in degraded/critical state")


class TelemetrySample(BaseModel):
    tick_index: int
    timestamp: str
    node_id: str
    rack_id: str
    node_type: NodeType
    cpu_pct: float
    ram_pct: float
    jvm_heap_pct: float
    disk_io_pct: float
    net_mbps: float
    gc_pause_ms: float
    health_state: NodeHealthState
    is_anomaly: bool


class AutoscalingEvent(BaseModel):
    event_id: str
    tick_index: int
    timestamp: str
    trigger_reason: str
    nodes_scaled: int
    target_node_type: NodeType
    response_time_ms: float
    status: str = "COMPLETED"


class RemediationActionRecord(BaseModel):
    action_id: str
    tick_index: int
    node_id: str
    action_type: str
    reason: str
    success: bool
    recovery_time_ms: float


class ClusterTickSummary(BaseModel):
    tick_index: int
    workload_profile: WorkloadProfile
    active_nodes_count: int
    healthy_nodes_count: int
    degraded_nodes_count: int
    critical_nodes_count: int
    avg_cpu_pct: float
    avg_ram_pct: float
    avg_jvm_heap_pct: float
    peak_disk_io_pct: float
    total_cluster_throughput_tps: float
    anomalies_detected_count: int
    remediations_executed_count: int


class NodeSummary(BaseModel):
    node_id: str
    rack_id: str
    node_type: NodeType
    peak_cpu_pct: float
    peak_ram_pct: float
    peak_jvm_heap_pct: float
    peak_disk_io_pct: float
    max_gc_pause_ms: float
    final_health_state: NodeHealthState
    total_remediations: int


class DigitalTwinReport(BaseModel):
    simulation_id: str
    generated_at: str
    total_nodes: int
    total_racks: int
    total_ticks_simulated: int
    total_events_generated: int
    peak_simulated_tps: float
    average_simulated_tps: float
    p95_gc_pause_ms: float
    total_anomalies_detected: int
    total_autonomous_remediations: int
    remediation_success_rate_pct: float
    autoscaling_events: List[AutoscalingEvent]
    cluster_health_score: float = Field(..., description="Overall score out of 100.0")
    resilience_grade: str = Field(..., description="e.g. A+, A, B")
    node_summaries: List[NodeSummary]
    tick_history: List[ClusterTickSummary]
