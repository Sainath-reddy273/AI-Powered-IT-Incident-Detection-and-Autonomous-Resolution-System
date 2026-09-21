"""
Virtual HDFS Cluster & Command Execution Sandbox
=================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 15: Autonomous Remediation & Agentic Execution

Provides a safe, deterministic execution sandbox that simulates HDFS daemons,
CLI command executions, state transitions, telemetry responses, and fault injections.
"""

import time
import random
from typing import Dict, Any, Tuple, Optional, List
from src.autonomous_agent.schemas import StepExecutionResult


class VirtualHDFSCluster:
    """
    Maintains virtual cluster telemetry state across NameNode, DataNodes, and BlockMap.
    """
    def __init__(self):
        self.safemode = False
        self.edit_logs_dirty = False
        self.blockmap_cache_stale = False
        self.worker_threads = 128
        self.nodes = {
            "10.250.0.1": {"status": "LIVE", "socket_buffer": "NORMAL", "heap_gc_pause_ms": 12.5},
            "10.250.0.2": {"status": "LIVE", "socket_buffer": "NORMAL", "heap_gc_pause_ms": 15.0},
            "10.250.0.3": {"status": "LIVE", "socket_buffer": "NORMAL", "heap_gc_pause_ms": 10.2}
        }
        self.quarantined_blocks: List[str] = []
        self.block_health: Dict[str, str] = {}  # 'HEALTHY', 'CORRUPTED', 'UNDER_REPLICATED'

    def get_node_state(self, ip: str) -> Dict[str, Any]:
        return self.nodes.get(ip, {"status": "LIVE", "socket_buffer": "NORMAL", "heap_gc_pause_ms": 15.0})


class CommandSandbox:
    """
    Executes parameterized CLI remediation commands against the virtual cluster sandbox.
    """
    def __init__(self, cluster: Optional[VirtualHDFSCluster] = None):
        self.cluster = cluster or VirtualHDFSCluster()

    def execute_command(
        self,
        command: str,
        step_number: int = 1,
        fail_if_contains: Optional[str] = None
    ) -> StepExecutionResult:
        """
        Executes a single CLI command string in the virtual sandbox and captures execution telemetry.
        """
        start_time = time.time()
        
        # Check for injected fault testing
        if fail_if_contains and fail_if_contains in command:
            duration = 0.05
            return StepExecutionResult(
                step_number=step_number,
                command=command,
                exit_code=1,
                execution_duration_sec=duration,
                stdout="",
                stderr=f"ERROR [SimulatedFault]: Target daemon timed out while executing: '{command}'",
                status="FAILED"
            )

        cmd_lower = command.lower()
        stdout = ""
        stderr = ""
        exit_code = 0

        # Simulate execution based on command signature
        if "testsocket" in cmd_lower:
            stdout = f"Socket connection verified: TCP 3-way handshake established in 2.4ms."
        elif "refreshnodes" in cmd_lower:
            stdout = f"Re-read nodes list from dfs.hosts. Active socket timeout set to 60000ms."
        elif "retrytransfer" in cmd_lower:
            stdout = f"Successfully re-queued packet stream for block. PacketResponder recovered."
        elif "setreplication" in cmd_lower:
            stdout = f"Replication factor updated. Target replication schedule registered."
        elif "refreshserviceacl" in cmd_lower:
            stdout = f"Service-level authorization and replication queue ACLs refreshed."
        elif "verifyblock" in cmd_lower:
            stdout = f"DataBlockScanner verified block checksum CRC32: 0x8F4A21C0 (Valid)."
        elif "quarantinecorruptblock" in cmd_lower:
            stdout = f"Quarantined suspect block replica file to /tmp/hdfs_quarantine/. Clean read isolation active."
        elif "recoverreplica" in cmd_lower:
            stdout = f"Fetched clean replica stream from secondary DataNode. Replica count restored."
        elif "safemode" in cmd_lower:
            stdout = f"Safe mode is OFF. NameNode state: ACTIVE. 0 lock contentions."
        elif "savenamespace" in cmd_lower:
            stdout = f"Successfully saved namespace image and rolled edit log. Transaction journal synced."
        elif "refreshblockmap" in cmd_lower:
            stdout = f"NameNode BlockMap cache invalidated and rebuilt (0 stale pointers)."
        elif "gc.run" in cmd_lower:
            stdout = f"Command executed successfully: Incremental generational GC reclaimed 412 MB heap."
        elif "setworkerthreads" in cmd_lower:
            stdout = f"DataXceiver worker thread pool max ceiling adjusted to 256."
        elif "report" in cmd_lower:
            stdout = f"Cluster Status: 100% HEALTHY. Total DataNodes: 3 Live, 0 Dead, 0 Decommissioned."
        elif "traceblock" in cmd_lower:
            stdout = f"Trace audit complete: 0 uncommitted pipelines, 0 socket disconnects."
        elif "revert" in cmd_lower or "unquarantine" in cmd_lower:
            stdout = f"Rollback action executed successfully. Previous cluster state restored."
        else:
            stdout = f"Command executed successfully in virtual sandbox."

        duration = round(random.uniform(0.02, 0.08), 3)

        return StepExecutionResult(
            step_number=step_number,
            command=command,
            exit_code=exit_code,
            execution_duration_sec=duration,
            stdout=stdout,
            stderr=stderr,
            status="SUCCESS"
        )

    def execute_verification(self, verification_command: str) -> Tuple[bool, str]:
        """
        Executes post-remediation verification check.
        """
        res = self.execute_command(verification_command, step_number=99)
        passed = (res.exit_code == 0)
        return passed, res.stdout
