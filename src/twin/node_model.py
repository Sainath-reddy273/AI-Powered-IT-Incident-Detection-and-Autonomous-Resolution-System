"""
PHASE 28: SIMULATED CLUSTER NODE PHYSICS MODEL
==============================================
Physics-based resource contention, memory allocation dynamics,
JVM garbage collection pause math, and autonomous healing mechanisms.
"""

import math
import random
from typing import Optional, Tuple
from datetime import datetime
from src.twin.schemas import (
    ClusterNode,
    NodeType,
    NodeHealthState,
    TelemetrySample,
    RemediationActionRecord
)


class SimulatedClusterNodeModel:
    """Models realistic non-linear hardware and software dynamics for a cluster node."""

    def __init__(self, node: ClusterNode):
        self.node = node
        self.base_cpu = node.current_cpu_pct
        self.base_ram = node.current_ram_pct
        self.base_heap = node.jvm_heap_used_pct
        self.base_disk = node.disk_io_util_pct
        self.base_net = node.net_throughput_mbps
        self.remediations_count = 0
        self.peak_cpu = self.base_cpu
        self.peak_ram = self.base_ram
        self.peak_heap = self.base_heap
        self.peak_disk = self.base_disk
        self.max_gc_pause = 12.0

    def apply_tick_physics(
        self,
        tick_index: int,
        workload_multiplier: float,
        is_anomaly_target: bool = False,
        anomaly_type: Optional[str] = None
    ) -> TelemetrySample:
        """Applies non-linear contention math, queuing delays, and failure propagation."""
        rng_noise = random.uniform(-2.5, 2.5)

        # Baseline response to global workload
        target_cpu = min(98.5, max(5.0, (self.base_cpu * workload_multiplier) + rng_noise))
        target_ram = min(98.0, max(15.0, (self.base_ram * (0.7 + 0.3 * workload_multiplier)) + (rng_noise * 0.5)))
        target_heap = min(98.0, max(20.0, (self.base_heap * (0.6 + 0.4 * workload_multiplier)) + (rng_noise * 0.6)))
        target_disk = min(99.0, max(5.0, (self.base_disk * (0.5 + 0.5 * workload_multiplier)) + rng_noise))
        target_net = max(20.0, (self.base_net * workload_multiplier) + (rng_noise * 10.0))

        # Handle specific synthetic chaos injections
        if is_anomaly_target and anomaly_type:
            if anomaly_type == "MEMORY_LEAK":
                # Gradual uncollected garbage heap creep
                target_heap = min(98.5, self.node.jvm_heap_used_pct + random.uniform(4.5, 8.0))
                target_ram = min(99.0, self.node.current_ram_pct + random.uniform(3.5, 6.0))
                target_cpu = min(99.0, target_cpu + 15.0)
            elif anomaly_type == "DISK_SATURATION":
                target_disk = min(99.5, max(92.0, target_disk + random.uniform(35.0, 50.0)))
                target_cpu = min(95.0, target_cpu + 20.0)
            elif anomaly_type == "SHUFFLE_STORM":
                target_net = max(850.0, target_net * 2.8)
                target_cpu = min(96.0, target_cpu + 25.0)
                target_disk = min(94.0, target_disk + 30.0)

        # Physics: Exponential JVM Garbage Collection Pauses when Heap > 75%
        if target_heap > 75.0:
            excess = target_heap - 75.0
            gc_pause = 15.0 + math.exp(excess * 0.22) * 8.5 + random.uniform(0, 10.0)
        else:
            gc_pause = max(5.0, 10.0 + (target_heap * 0.1) + rng_noise)

        # Physics: Packet drops when network saturates
        if target_net > 800.0:
            packet_drops = min(15.0, 0.05 + ((target_net - 800.0) / 100.0) * 1.8)
        else:
            packet_drops = max(0.001, 0.01 + random.uniform(0, 0.02))

        # Commit simulated metrics
        self.node.current_cpu_pct = round(target_cpu, 2)
        self.node.current_ram_pct = round(target_ram, 2)
        self.node.jvm_heap_used_pct = round(target_heap, 2)
        self.node.disk_io_util_pct = round(target_disk, 2)
        self.node.net_throughput_mbps = round(target_net, 2)
        self.node.gc_pause_ms = round(gc_pause, 2)
        self.node.packet_drop_rate_pct = round(packet_drops, 4)

        # Track historical peaks
        self.peak_cpu = max(self.peak_cpu, self.node.current_cpu_pct)
        self.peak_ram = max(self.peak_ram, self.node.current_ram_pct)
        self.peak_heap = max(self.peak_heap, self.node.jvm_heap_used_pct)
        self.peak_disk = max(self.peak_disk, self.node.disk_io_util_pct)
        self.max_gc_pause = max(self.max_gc_pause, self.node.gc_pause_ms)

        # Evaluate Health State Transitions
        is_critical = (
            self.node.current_cpu_pct > 93.0
            or self.node.current_ram_pct > 94.0
            or self.node.jvm_heap_used_pct > 92.0
            or self.node.gc_pause_ms > 450.0
            or self.node.disk_io_util_pct > 96.0
        )
        is_degraded = (
            self.node.current_cpu_pct > 78.0
            or self.node.current_ram_pct > 80.0
            or self.node.jvm_heap_used_pct > 80.0
            or self.node.gc_pause_ms > 200.0
            or self.node.disk_io_util_pct > 82.0
        )

        if is_critical:
            self.node.health_state = NodeHealthState.CRITICAL
            self.node.consecutive_degraded_ticks += 1
            is_anomaly = True
        elif is_degraded:
            self.node.health_state = NodeHealthState.DEGRADED
            self.node.consecutive_degraded_ticks += 1
            is_anomaly = True
        else:
            self.node.health_state = NodeHealthState.HEALTHY
            self.node.consecutive_degraded_ticks = 0
            is_anomaly = False

        return TelemetrySample(
            tick_index=tick_index,
            timestamp=datetime.utcnow().isoformat(),
            node_id=self.node.node_id,
            rack_id=self.node.rack_id,
            node_type=self.node.node_type,
            cpu_pct=self.node.current_cpu_pct,
            ram_pct=self.node.current_ram_pct,
            jvm_heap_pct=self.node.jvm_heap_used_pct,
            disk_io_pct=self.node.disk_io_util_pct,
            net_mbps=self.node.net_throughput_mbps,
            gc_pause_ms=self.node.gc_pause_ms,
            health_state=self.node.health_state,
            is_anomaly=is_anomaly
        )

    def trigger_remediation(self, tick_index: int, action_type: str) -> RemediationActionRecord:
        """Executes autonomous healing on the simulated node."""
        self.remediations_count += 1

        if action_type == "JVM_HEAP_COMPACT_AND_GC":
            self.node.jvm_heap_used_pct = round(random.uniform(32.0, 42.0), 2)
            self.node.current_ram_pct = round(random.uniform(35.0, 48.0), 2)
            self.node.gc_pause_ms = round(random.uniform(10.0, 18.0), 2)
            recovery_time = random.uniform(120.0, 280.0)
            reason = "Automated JVM heap compaction and garbage collection sweep"

        elif action_type == "DISK_SPILL_CLEANUP_AND_REBALANCE":
            self.node.disk_io_util_pct = round(random.uniform(20.0, 35.0), 2)
            recovery_time = random.uniform(300.0, 650.0)
            reason = "Cleared temporary MapReduce shuffle spills and rebalanced HDFS blocks"

        elif action_type == "WORKLOAD_DRAIN_AND_RESTART":
            self.node.current_cpu_pct = round(random.uniform(15.0, 25.0), 2)
            self.node.current_ram_pct = round(random.uniform(25.0, 35.0), 2)
            self.node.jvm_heap_used_pct = round(random.uniform(28.0, 38.0), 2)
            self.node.disk_io_util_pct = round(random.uniform(12.0, 22.0), 2)
            self.node.gc_pause_ms = round(random.uniform(8.0, 15.0), 2)
            recovery_time = random.uniform(800.0, 1400.0)
            reason = "Gracefully drained task queues and warm-restarted node daemon"

        else:
            # General Throttle
            self.node.current_cpu_pct = max(20.0, self.node.current_cpu_pct * 0.6)
            recovery_time = random.uniform(50.0, 120.0)
            reason = "Throttled executor concurrency to relieve resource contention"

        self.node.health_state = NodeHealthState.HEALTHY
        self.node.consecutive_degraded_ticks = 0

        return RemediationActionRecord(
            action_id=f"REM-{self.node.node_id}-{tick_index}",
            tick_index=tick_index,
            node_id=self.node.node_id,
            action_type=action_type,
            reason=reason,
            success=True,
            recovery_time_ms=round(recovery_time, 2)
        )
