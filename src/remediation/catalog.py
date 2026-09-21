"""
Remediation Playbook Catalog
=============================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 14: Resolution Recommendation Engine

Authoritative catalog of 6 verified operational playbooks covering all HDFS failure domains.
"""

from typing import List, Dict, Any
from pathlib import Path
import json
import pandas as pd

from src.remediation.schemas import (
    ActionStep,
    RollbackProcedure,
    RemediationPlaybook,
)


PLAYBOOK_CATALOG: List[RemediationPlaybook] = [
    # --------------------------------------------------------------------------
    # 1. PB-NET-01: Network Socket Exception Mitigation
    # --------------------------------------------------------------------------
    RemediationPlaybook(
        playbook_id="PB-NET-01",
        name="DataNode Network Socket Timeout & Buffer Tuning",
        target_incident_category="Network_Socket_Exception",
        target_root_causes=[
            "RC-01: Network_Socket_Timeout",
            "RC-99: Insufficient_Telemetry_or_Unknown",
            "RC-99: Unknown_Anomalous_Pattern"
        ],
        severity_scope=["High", "Medium", "Critical"],
        risk_level="Low",
        execution_type="Automated_Candidate",
        prerequisites=[
            "DataNode process is running on target host",
            "Network route to DataNode IP is reachable",
            "Cluster is not in safemode"
        ],
        action_steps=[
            ActionStep(
                step_number=1,
                name="Test DataNode Socket Responsiveness",
                command_template="hdfs dfsadmin -testSocket -node {IP}",
                description="Sends lightweight TCP handshake to verify socket health on target DataNode.",
                target_daemon="DataNode",
                estimated_duration_sec=5,
                is_destructive=False
            ),
            ActionStep(
                step_number=2,
                name="Refresh DataNode Socket Buffer Configuration",
                command_template="hdfs dfsadmin -refreshNodes",
                description="Hot-reloads DataNode socket timeout parameters without restarting daemon.",
                target_daemon="DataNode",
                estimated_duration_sec=10,
                is_destructive=False
            ),
            ActionStep(
                step_number=3,
                name="Trigger Peer Connection Retry",
                command_template="hdfs dfsadmin -retryTransfer -block {BLOCK_ID}",
                description="Instructs PacketResponder to reconnect to peer and resume packet stream.",
                target_daemon="DataNode$PacketResponder",
                estimated_duration_sec=15,
                is_destructive=False
            ),
        ],
        rollback_procedure=RollbackProcedure(
            rollback_id="RB-NET-01",
            description="Reverts socket buffer configurations to cluster default.",
            rollback_commands=["hdfs dfsadmin -revertSocketConfig"],
            verification_query="hdfs dfsadmin -testSocket -node {IP}",
            max_rollback_time_sec=15
        ),
        verification_step="hdfs fsck -blockId {BLOCK_ID} -files -blocks -locations",
        estimated_recovery_time_sec=30,
        keywords=["Socket_Timeout_Tuning", "DataNode_Network_Buffer_Check", "Peer_Connection_Retry", "PacketResponder"]
    ),

    # --------------------------------------------------------------------------
    # 2. PB-REP-01: Replication Transfer Recovery
    # --------------------------------------------------------------------------
    RemediationPlaybook(
        playbook_id="PB-REP-01",
        name="Block Under-Replication & Target DataNode Transfer Recovery",
        target_incident_category="Replication_Transfer_Failure",
        target_root_causes=[
            "RC-02: Replication_Target_Exhaustion",
            "RC-99: Insufficient_Telemetry_or_Unknown",
            "RC-99: Unknown_Anomalous_Pattern"
        ],
        severity_scope=["High", "Medium", "Critical"],
        risk_level="Medium",
        execution_type="Manual_Approval_Required",
        prerequisites=[
            "At least 2 healthy DataNodes online in cluster",
            "Target storage directory has > 10GB free space"
        ],
        action_steps=[
            ActionStep(
                step_number=1,
                name="Inspect Current Replica Placement",
                command_template="hdfs fsck -blockId {BLOCK_ID} -locations",
                description="Audits current replica count and identifies missing replica targets.",
                target_daemon="NameNode",
                estimated_duration_sec=5,
                is_destructive=False
            ),
            ActionStep(
                step_number=2,
                name="Re-queue Block for Accelerated Replication",
                command_template="hdfs dfsadmin -setReplication 3 /hdfs_blocks/{BLOCK_ID}",
                description="Signals NameNode to schedule immediate replication transfer to healthy DataNode.",
                target_daemon="NameNode",
                estimated_duration_sec=20,
                is_destructive=False
            ),
            ActionStep(
                step_number=3,
                name="Refresh Replication Queue Service ACLs",
                command_template="hdfs dfsadmin -refreshServiceAcl",
                description="Clears stale replication transfer queue locks on DataNode daemons.",
                target_daemon="DataNode",
                estimated_duration_sec=10,
                is_destructive=False
            ),
        ],
        rollback_procedure=RollbackProcedure(
            rollback_id="RB-REP-01",
            description="Restores replication factor to baseline if pipeline over-utilizes bandwidth.",
            rollback_commands=["hdfs dfsadmin -setReplication 2 /hdfs_blocks/{BLOCK_ID}"],
            verification_query="hdfs fsck -blockId {BLOCK_ID}",
            max_rollback_time_sec=20
        ),
        verification_step="hdfs fsck -blockId {BLOCK_ID} | grep 'HEALTHY'",
        estimated_recovery_time_sec=45,
        keywords=["Replication_Target_Queue_Audit", "DataNode_Disk_Space_Check", "Force_Block_Replication", "Transfer"]
    ),

    # --------------------------------------------------------------------------
    # 3. PB-STR-01: Storage Verification & Checksum Issue
    # --------------------------------------------------------------------------
    RemediationPlaybook(
        playbook_id="PB-STR-01",
        name="DataBlockScanner Integrity Verification & Local FSDataset Quarantine",
        target_incident_category="Storage_Verification_Issue",
        target_root_causes=[
            "RC-03: Storage_Block_Verification_Mismatch",
            "RC-99: Insufficient_Telemetry_or_Unknown",
            "RC-99: Unknown_Anomalous_Pattern"
        ],
        severity_scope=["Critical", "High", "Medium"],
        risk_level="High",
        execution_type="Manual_Approval_Required",
        prerequisites=[
            "At least one valid replica confirmed on secondary DataNode",
            "Disk filesystem read-only checks passed"
        ],
        action_steps=[
            ActionStep(
                step_number=1,
                name="Trigger On-Demand Block Checksum Verification",
                command_template="hdfs datanode -verifyBlock {BLOCK_ID}",
                description="Forces DataBlockScanner to re-calculate CRC32 block checksum.",
                target_daemon="DataBlockScanner",
                estimated_duration_sec=10,
                is_destructive=False
            ),
            ActionStep(
                step_number=2,
                name="Quarantine Corrupted Local Replica File",
                command_template="hdfs datanode -quarantineCorruptBlock {BLOCK_ID} --node {IP}",
                description="Moves corrupted block file to quarantine directory to prevent bad reads.",
                target_daemon="FSDataset",
                estimated_duration_sec=15,
                is_destructive=True
            ),
            ActionStep(
                step_number=3,
                name="Request Fresh Replica Replacement from Secondary Node",
                command_template="hdfs dfsadmin -recoverReplica {BLOCK_ID}",
                description="Instructs NameNode to copy clean verified replica from alternate DataNode.",
                target_daemon="NameNode",
                estimated_duration_sec=30,
                is_destructive=False
            ),
        ],
        rollback_procedure=RollbackProcedure(
            rollback_id="RB-STR-01",
            description="Restores quarantined block if verified checksum was false positive.",
            rollback_commands=["hdfs datanode -unquarantineBlock {BLOCK_ID} --node {IP}"],
            verification_query="hdfs fsck -blockId {BLOCK_ID}",
            max_rollback_time_sec=30
        ),
        verification_step="hdfs fsck -blockId {BLOCK_ID} -includeCorrupt",
        estimated_recovery_time_sec=60,
        keywords=["DataBlockScanner_Trigger", "Local_FSDataset_Integrity_Check", "Replica_Checksum_Validation", "FSDataset"]
    ),

    # --------------------------------------------------------------------------
    # 4. PB-NN-01: NameNode Metadata Lock Contention
    # --------------------------------------------------------------------------
    RemediationPlaybook(
        playbook_id="PB-NN-01",
        name="NameNode BlockMap Lock Contention & Transaction Journal Sync",
        target_incident_category="NameNode_Metadata_Anomaly",
        target_root_causes=[
            "RC-04: NameNode_BlockMap_Lock_Contention",
            "RC-99: Insufficient_Telemetry_or_Unknown",
            "RC-99: Unknown_Anomalous_Pattern"
        ],
        severity_scope=["Medium", "High", "Low"],
        risk_level="Low",
        execution_type="Automated_Candidate",
        prerequisites=[
            "NameNode active state is PRIMARY",
            "JournalNodes are synchronized"
        ],
        action_steps=[
            ActionStep(
                step_number=1,
                name="Inspect Safemode and Lock Monitor Status",
                command_template="hdfs dfsadmin -safemode get",
                description="Checks if NameNode is in safemode or undergoing heavy checkpoint lock.",
                target_daemon="NameNode",
                estimated_duration_sec=5,
                is_destructive=False
            ),
            ActionStep(
                step_number=2,
                name="Flush Edit Log Journal Transactions",
                command_template="hdfs dfsadmin -saveNamespace",
                description="Forces dirty metadata checkpoint write to release namespace write locks.",
                target_daemon="NameNode",
                estimated_duration_sec=15,
                is_destructive=False
            ),
            ActionStep(
                step_number=3,
                name="Refresh NameNode BlockMap Registration Cache",
                command_template="hdfs dfsadmin -refreshBlockMap",
                description="Invalidates stale block map cache entries to resolve registration stalls.",
                target_daemon="NameNode$FSNamesystem",
                estimated_duration_sec=10,
                is_destructive=False
            ),
        ],
        rollback_procedure=RollbackProcedure(
            rollback_id="RB-NN-01",
            description="Re-enables default block map caching if cache reload causes read spikes.",
            rollback_commands=["hdfs dfsadmin -revertBlockMapCache"],
            verification_query="hdfs dfsadmin -safemode get",
            max_rollback_time_sec=10
        ),
        verification_step="hdfs dfsadmin -safemode get",
        estimated_recovery_time_sec=30,
        keywords=["NameNode_Lock_Audit", "BlockMap_Cache_Tuning", "Metadata_Sync_Verification", "FSNamesystem"]
    ),

    # --------------------------------------------------------------------------
    # 5. PB-RES-01: JVM Resource Degradation & GC Pauses
    # --------------------------------------------------------------------------
    RemediationPlaybook(
        playbook_id="PB-RES-01",
        name="JVM Garbage Collection & Worker Thread Pool Optimization",
        target_incident_category="System_Resource_Degradation",
        target_root_causes=[
            "RC-05: Resource_Starvation_GarbageCollection",
            "RC-99: Insufficient_Telemetry_or_Unknown",
            "RC-99: Unknown_Anomalous_Pattern"
        ],
        severity_scope=["Medium", "Low", "High"],
        risk_level="Low",
        execution_type="Automated_Candidate",
        prerequisites=[
            "Host memory utilization < 95%",
            "JVM runtime tools (jcmd, jstat) installed"
        ],
        action_steps=[
            ActionStep(
                step_number=1,
                name="Sample DataNode JVM Heap & GC Pause Metrics",
                command_template="jstat -gcutil $(pgrep -f datanode) 1000 3",
                description="Measures Young/Old generation utilization and GC latency pauses.",
                target_daemon="JVM",
                estimated_duration_sec=5,
                is_destructive=False
            ),
            ActionStep(
                step_number=2,
                name="Trigger Incremental JVM Garbage Collection",
                command_template="jcmd $(pgrep -f datanode) GC.run",
                description="Performs non-blocking generational heap compaction to free stuck memory.",
                target_daemon="JVM",
                estimated_duration_sec=10,
                is_destructive=False
            ),
            ActionStep(
                step_number=3,
                name="Optimize Worker Thread Pool Capacity",
                command_template="hdfs dfsadmin -setWorkerThreads 256",
                description="Expands DataXceiver worker thread pool ceiling to prevent queuing delays.",
                target_daemon="DataNode",
                estimated_duration_sec=10,
                is_destructive=False
            ),
        ],
        rollback_procedure=RollbackProcedure(
            rollback_id="RB-RES-01",
            description="Reverts thread pool size to default (128 threads).",
            rollback_commands=["hdfs dfsadmin -setWorkerThreads 128"],
            verification_query="jstat -gcutil $(pgrep -f datanode) 1000 1",
            max_rollback_time_sec=10
        ),
        verification_step="jstat -gcutil $(pgrep -f datanode) 1000 1",
        estimated_recovery_time_sec=25,
        keywords=["JVM_GC_Pause_Investigation", "System_Load_Profiling", "Thread_Pool_Capacity_Check", "Resource"]
    ),

    # --------------------------------------------------------------------------
    # 6. PB-GEN-01: General Diagnostics & Health Audit (Fallback)
    # --------------------------------------------------------------------------
    RemediationPlaybook(
        playbook_id="PB-GEN-01",
        name="General Telemetry Diagnostic & Node Health Audit",
        target_incident_category="All",
        target_root_causes=[
            "RC-99: Insufficient_Telemetry_or_Unknown",
            "RC-99: Unknown_Anomalous_Pattern"
        ],
        severity_scope=["Low", "Medium", "High", "Critical"],
        risk_level="Low",
        execution_type="Automated_Candidate",
        prerequisites=["Cluster network accessible"],
        action_steps=[
            ActionStep(
                step_number=1,
                name="Execute Cluster Live Node Audit",
                command_template="hdfs dfsadmin -report -live",
                description="Audits health, capacity, and active state across all cluster DataNodes.",
                target_daemon="NameNode",
                estimated_duration_sec=5,
                is_destructive=False
            ),
            ActionStep(
                step_number=2,
                name="Collect Target Block Trace Diagnostics",
                command_template="hdfs dfsadmin -traceBlock {BLOCK_ID}",
                description="Captures complete end-to-end trace telemetry for anomalous block ID.",
                target_daemon="NameNode",
                estimated_duration_sec=10,
                is_destructive=False
            ),
        ],
        rollback_procedure=RollbackProcedure(
            rollback_id="RB-GEN-01",
            description="Diagnostic operation has no state modifications to revert.",
            rollback_commands=["echo 'Diagnostic completed; no state changes to revert.'"],
            verification_query="hdfs dfsadmin -report",
            max_rollback_time_sec=5
        ),
        verification_step="hdfs dfsadmin -report",
        estimated_recovery_time_sec=15,
        keywords=["Trace_Diagnostics", "Log_Telemetry_Audit", "Health_Check"]
    )
]


def save_playbook_catalog(
    output_json_path: str = "data/knowledge_base/playbooks.json",
    output_csv_path: str = "data/knowledge_base/playbooks.csv"
):
    """Persists the playbook catalog in both JSON and CSV formats."""
    Path(output_json_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Save JSON
    data = [pb.to_dict() for pb in PLAYBOOK_CATALOG]
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        
    # Save CSV
    rows = []
    for pb in PLAYBOOK_CATALOG:
        rows.append({
            "Playbook_ID": pb.playbook_id,
            "Name": pb.name,
            "Target_Incident_Category": pb.target_incident_category,
            "Target_Root_Causes": "; ".join(pb.target_root_causes),
            "Risk_Level": pb.risk_level,
            "Execution_Type": pb.execution_type,
            "Total_Action_Steps": len(pb.action_steps),
            "Estimated_Recovery_Time_Sec": pb.estimated_recovery_time_sec,
            "Keywords": ", ".join(pb.keywords)
        })
    df = pd.DataFrame(rows)
    df.to_csv(output_csv_path, index=False)
