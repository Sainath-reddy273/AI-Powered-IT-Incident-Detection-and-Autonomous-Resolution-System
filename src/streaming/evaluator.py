"""
Streaming Evaluator & Latency Profiling
========================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 17: Real-Time Streaming Ingestion Engine

Evaluates streaming throughput, latency percentiles, and fidelity against batch ML predictions.
"""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
from src.streaming.schemas import StreamAlert, StreamingMetrics


def evaluate_streaming_suite(
    alerts: List[StreamAlert],
    metrics: StreamingMetrics,
    df_batch_anomaly: pd.DataFrame
) -> Dict[str, Any]:
    """
    Evaluates streaming performance, latency percentiles, and alignment with batch models.
    """
    total_streamed = metrics.total_events_streamed
    total_alerts = len(alerts)

    # Compare alerts with batch predictions
    stream_anom_lines = set(a.line_id for a in alerts)
    batch_anom_lines = set(df_batch_anomaly[df_batch_anomaly["Predicted_Anomaly"] == 1]["LineId"].tolist())

    tp = len(stream_anom_lines.intersection(batch_anom_lines))
    fp = len(stream_anom_lines - batch_anom_lines)
    fn = len(batch_anom_lines - stream_anom_lines)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 1.0

    sev_dist: Dict[str, int] = {}
    for a in alerts:
        sev_dist[a.severity_tier] = sev_dist.get(a.severity_tier, 0) + 1

    return {
        "Total_Events_Streamed": total_streamed,
        "Total_Alerts_Emitted": total_alerts,
        "Streaming_Throughput_EPS": metrics.throughput_eps,
        "Avg_Processing_Latency_MS": metrics.avg_latency_ms,
        "P50_Latency_MS": metrics.p50_latency_ms,
        "P95_Latency_MS": metrics.p95_latency_ms,
        "P99_Latency_MS": metrics.p99_latency_ms,
        "Batch_Fidelity_Precision": precision,
        "Batch_Fidelity_Recall": recall,
        "Batch_Fidelity_F1": f1,
        "Severity_Alert_Breakdown": sev_dist,
    }
