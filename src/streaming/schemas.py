"""
Streaming Schemas & Event Models
=================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 17: Real-Time Streaming Ingestion Engine

Defines data models for:
- Individual Stream Log Events & Topic Payloads
- Stateful Sliding-Window Buffers & Feature States
- Real-Time Anomaly Alerts & Telemetry Notifications
- High-Throughput Streaming Performance Metrics
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
import json


@dataclass
class StreamEvent:
    """An individual log event traveling through the streaming pipeline."""
    event_id: str
    line_id: int
    timestamp: str
    component: str
    template_id: str
    block_id: str
    ip_address: str
    message: str
    ingestion_timestamp: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class StreamAlert:
    """A real-time anomaly alert emitted when streaming score exceeds the threshold."""
    alert_id: str
    event_id: str
    line_id: int
    block_id: str
    component: str
    anomaly_score: float
    threshold: float
    severity_tier: str
    processing_latency_ms: float
    emitted_timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


@dataclass
class StreamingMetrics:
    """End-to-end performance and latency telemetry for streaming ingestion."""
    total_events_streamed: int
    total_alerts_emitted: int
    throughput_eps: float
    avg_latency_ms: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    total_duration_sec: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
