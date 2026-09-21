"""
Real-Time Streaming Engine
===========================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 17: Real-Time Streaming Ingestion Engine

Orchestrates the streaming producer, consumer, and real-time alert dispatching.
"""

import time
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from src.streaming.schemas import StreamEvent, StreamAlert, StreamingMetrics
from src.streaming.producer import LogStreamProducer
from src.streaming.consumer import StreamingAnomalyConsumer


class RealTimeStreamingEngine:
    """
    Main Streaming Engine orchestrating real-time log ingestion and anomaly scoring.
    """
    def __init__(
        self,
        producer: Optional[LogStreamProducer] = None,
        consumer: Optional[StreamingAnomalyConsumer] = None
    ):
        self.producer = producer or LogStreamProducer()
        self.consumer = consumer or StreamingAnomalyConsumer()

    def run_streaming_simulation(
        self,
        max_events: Optional[int] = None,
        simulated_delay_sec: float = 0.0
    ) -> Tuple[List[StreamAlert], StreamingMetrics]:
        """
        Runs streaming ingestion over the event stream and records high-resolution telemetry.
        """
        alerts: List[StreamAlert] = []
        t_global_start = time.perf_counter()

        for event in self.producer.generate_events(max_events=max_events, simulated_delay_sec=simulated_delay_sec):
            score, alert = self.consumer.process_event(event)
            if alert:
                alerts.append(alert)

        t_global_end = time.perf_counter()
        total_duration = max(0.001, t_global_end - t_global_start)
        total_events = self.consumer.total_processed
        throughput = total_events / total_duration

        latencies = self.consumer.latencies_ms
        avg_lat = float(np.mean(latencies)) if latencies else 0.0
        p50_lat = float(np.percentile(latencies, 50)) if latencies else 0.0
        p95_lat = float(np.percentile(latencies, 95)) if latencies else 0.0
        p99_lat = float(np.percentile(latencies, 99)) if latencies else 0.0

        metrics = StreamingMetrics(
            total_events_streamed=total_events,
            total_alerts_emitted=len(alerts),
            throughput_eps=round(throughput, 2),
            avg_latency_ms=round(avg_lat, 3),
            p50_latency_ms=round(p50_lat, 3),
            p95_latency_ms=round(p95_lat, 3),
            p99_latency_ms=round(p99_lat, 3),
            total_duration_sec=round(total_duration, 4)
        )

        return alerts, metrics
