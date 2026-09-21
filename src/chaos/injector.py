"""
Chaos Fault Injector Engine
===========================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 19: Chaos Engineering & System Resilience Testing

Injects controlled synthetic failure modes into telemetry streams, features,
and cluster states to stress-test system detection and remediation resilience.
"""

import copy
import random
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple
from src.chaos.schemas import ChaosFaultConfig, ChaosScenarioType


class ChaosFaultInjector:
    """
    Simulates real-world distributed systems failure modes across 5 major scenarios:
    1. Network Partition & Socket Drops
    2. DataNode Replica Corruption & Block Drop
    3. JVM Memory Pressure & Heavy GC Freeze
    4. Cascading Failover & Thundering Herd
    5. Byzantine Corrupt Telemetry Stream
    """

    def __init__(self, random_seed: int = 42):
        self.random_seed = random_seed
        random.seed(random_seed)
        np.random.seed(random_seed)

    def get_default_scenarios(self) -> List[ChaosFaultConfig]:
        """
        Returns the standard 5-scenario enterprise chaos testing catalog.
        """
        return [
            ChaosFaultConfig(
                scenario_id="CHAOS-SCN-01",
                scenario_type=ChaosScenarioType.NETWORK_PARTITION,
                name="DataNode Network Partition & Socket Drops",
                description="Simulates intermittent socket connection resets, TCP packet loss, and latency jitter.",
                fault_injection_rate=0.25,
                target_components=["DataNode", "PacketResponder"],
                parameters={"packet_loss_rate": 0.35, "jitter_ms": 120.0}
            ),
            ChaosFaultConfig(
                scenario_id="CHAOS-SCN-02",
                scenario_type=ChaosScenarioType.STORAGE_CORRUPTION,
                name="Replica Checksum Corruption & Block Drop",
                description="Simulates corrupted replica disk sectors, checksum validation failures, and missing block drops.",
                fault_injection_rate=0.20,
                target_components=["DataBlockScanner", "BlockReceiver"],
                parameters={"checksum_fail_prob": 0.40, "silent_corruption": True}
            ),
            ChaosFaultConfig(
                scenario_id="CHAOS-SCN-03",
                scenario_type=ChaosScenarioType.JVM_MEMORY_PRESSURE,
                name="JVM Heap Exhaustion & Stop-The-World GC Pause",
                description="Simulates JVM OutOfMemory pressure, heavy thread starvation, and multi-second GC freezes.",
                fault_injection_rate=0.20,
                target_components=["NameNode", "DataNode"],
                parameters={"heap_pressure_pct": 98.5, "gc_pause_spike_sec": 4.5}
            ),
            ChaosFaultConfig(
                scenario_id="CHAOS-SCN-04",
                scenario_type=ChaosScenarioType.CASCADING_FAILOVER,
                name="Cascading Failover & Re-Replication Storm",
                description="Simulates simultaneous multi-node failure forcing a massive thundering-herd replication queue.",
                fault_injection_rate=0.30,
                target_components=["DataNode", "ReplicationMonitor"],
                parameters={"failed_nodes": 2, "burst_replication_factor": 5}
            ),
            ChaosFaultConfig(
                scenario_id="CHAOS-SCN-05",
                scenario_type=ChaosScenarioType.BYZANTINE_TELEMETRY,
                name="Byzantine Corrupt Log Stream & Schema Noise",
                description="Simulates malformed timestamps, truncated payloads, missing fields, and noisy telemetry.",
                fault_injection_rate=0.15,
                target_components=["LogCollector", "StreamParser"],
                parameters={"corrupt_timestamps": True, "drop_fields": True, "garbage_bytes": True}
            ),
        ]

    def inject_network_partition(
        self, df_logs: pd.DataFrame, config: ChaosFaultConfig
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Scenario 1: Injects socket resets and EOF exceptions.
        """
        df = df_logs.copy()
        n_samples = int(len(df) * config.fault_injection_rate)
        indices = np.random.choice(df.index, size=n_samples, replace=False)
        
        for idx in indices:
            df.loc[idx, "EventTemplate"] = "PacketResponder * for block * Interrupted"
            df.loc[idx, "EventId"] = "E3"
            df.loc[idx, "Content"] = f"PacketResponder {df.loc[idx, 'BlockId']} for block {df.loc[idx, 'BlockId']} Interrupted (SocketTimeoutException: Connection timed out)"
            df.loc[idx, "Component"] = "PacketResponder"

        telemetry = {
            "scenario": config.name,
            "faults_injected": n_samples,
            "synthetic_drops": int(n_samples * config.parameters.get("packet_loss_rate", 0.35)),
            "simulated_jitter_ms": config.parameters.get("jitter_ms", 120.0)
        }
        return df, telemetry

    def inject_storage_corruption(
        self, df_logs: pd.DataFrame, config: ChaosFaultConfig
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Scenario 2: Injects block checksum corruption and dropped blocks.
        """
        df = df_logs.copy()
        n_samples = int(len(df) * config.fault_injection_rate)
        indices = np.random.choice(df.index, size=n_samples, replace=False)

        for idx in indices:
            df.loc[idx, "EventTemplate"] = "Verification for * failed"
            df.loc[idx, "EventId"] = "E8"
            df.loc[idx, "Content"] = f"Verification for {df.loc[idx, 'BlockId']} failed: ChecksumException: Checksum error at offset 4194304"
            df.loc[idx, "Component"] = "DataBlockScanner"

        telemetry = {
            "scenario": config.name,
            "faults_injected": n_samples,
            "corrupted_replicas": n_samples,
            "checksum_errors_logged": n_samples
        }
        return df, telemetry

    def inject_jvm_memory_pressure(
        self, df_logs: pd.DataFrame, config: ChaosFaultConfig
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Scenario 3: Injects JVM heap pressure, thread lockups, and slow RPC logs.
        """
        df = df_logs.copy()
        n_samples = int(len(df) * config.fault_injection_rate)
        indices = np.random.choice(df.index, size=n_samples, replace=False)

        for idx in indices:
            df.loc[idx, "EventTemplate"] = "Received block * of size * from *"
            df.loc[idx, "Content"] = f"WARN: JVM GC Pause 4520ms exceeded threshold. Received block {df.loc[idx, 'BlockId']} with thread delay."
            df.loc[idx, "Component"] = "NameNode"

        telemetry = {
            "scenario": config.name,
            "faults_injected": n_samples,
            "heap_saturation_pct": config.parameters.get("heap_pressure_pct", 98.5),
            "max_gc_pause_spike_sec": config.parameters.get("gc_pause_spike_sec", 4.5)
        }
        return df, telemetry

    def inject_cascading_failover(
        self, df_logs: pd.DataFrame, config: ChaosFaultConfig
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Scenario 4: Injects multi-node crash events and replication storms.
        """
        df = df_logs.copy()
        n_samples = int(len(df) * config.fault_injection_rate)
        indices = np.random.choice(df.index, size=n_samples, replace=False)

        for idx in indices:
            df.loc[idx, "EventTemplate"] = "BLOCK* NameSystem.addStoredBlock: blockMap updated: * is added to * size *"
            df.loc[idx, "EventId"] = "E5"
            df.loc[idx, "Content"] = f"BLOCK* NameSystem.addStoredBlock: blockMap updated: {df.loc[idx, 'BlockId']} is added to 10.250.0.1:50010 due to emergency failover re-replication."
            df.loc[idx, "Component"] = "NameSystem"

        telemetry = {
            "scenario": config.name,
            "faults_injected": n_samples,
            "nodes_crashed": config.parameters.get("failed_nodes", 2),
            "replication_storm_multiplier": config.parameters.get("burst_replication_factor", 5)
        }
        return df, telemetry

    def inject_byzantine_telemetry(
        self, df_logs: pd.DataFrame, config: ChaosFaultConfig
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Scenario 5: Injects malformed, truncated, and noisy telemetry entries.
        """
        df = df_logs.copy()
        n_samples = int(len(df) * config.fault_injection_rate)
        indices = np.random.choice(df.index, size=n_samples, replace=False)

        for idx in indices:
            perturb_type = random.choice(["malformed_date", "truncated_body", "garbage_chars", "missing_block"])
            if perturb_type == "malformed_date":
                df.loc[idx, "Date"] = "081109-INVALID-TIME"
            elif perturb_type == "truncated_body":
                df.loc[idx, "Content"] = "ERR_TRUNCATED_PACKET_STREAM_###"
            elif perturb_type == "garbage_chars":
                df.loc[idx, "Content"] = f"\x00\x01\xFF Corrupted binary header {df.loc[idx, 'BlockId']}"
            elif perturb_type == "missing_block":
                df.loc[idx, "Content"] = "WARN: Missing block metadata identifier in stream"

        telemetry = {
            "scenario": config.name,
            "faults_injected": n_samples,
            "schema_noise_types": ["malformed_date", "truncated_body", "garbage_chars", "missing_block"]
        }
        return df, telemetry

    def apply_chaos(
        self, df_logs: pd.DataFrame, config: ChaosFaultConfig
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Dispatches to the appropriate chaos injection method based on scenario type.
        """
        if config.scenario_type == ChaosScenarioType.NETWORK_PARTITION:
            return self.inject_network_partition(df_logs, config)
        elif config.scenario_type == ChaosScenarioType.STORAGE_CORRUPTION:
            return self.inject_storage_corruption(df_logs, config)
        elif config.scenario_type == ChaosScenarioType.JVM_MEMORY_PRESSURE:
            return self.inject_jvm_memory_pressure(df_logs, config)
        elif config.scenario_type == ChaosScenarioType.CASCADING_FAILOVER:
            return self.inject_cascading_failover(df_logs, config)
        elif config.scenario_type == ChaosScenarioType.BYZANTINE_TELEMETRY:
            return self.inject_byzantine_telemetry(df_logs, config)
        else:
            return df_logs.copy(), {"status": "NOOP"}
