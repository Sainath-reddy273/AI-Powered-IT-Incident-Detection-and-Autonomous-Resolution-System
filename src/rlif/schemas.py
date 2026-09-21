"""
PHASE 31: NEURO-SYMBOLIC RLIF OPTIMIZATION SCHEMAS
==================================================
Pydantic data contracts for RL states, discrete agent actions, reward metrics,
symbolic LTL guardrail proofs, and continuous policy improvement histories.
"""

from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class RLActionType(str, Enum):
    FLUSH_COMPACT_HEAP = "FLUSH_COMPACT_HEAP"
    CLEAN_DISK_SPILL = "CLEAN_DISK_SPILL"
    REBALANCE_HDFS_BLOCKS = "REBALANCE_HDFS_BLOCKS"
    THROTTLE_CONCURRENCY = "THROTTLE_CONCURRENCY"
    WARM_MIGRATE_CONTAINER = "WARM_MIGRATE_CONTAINER"
    RESTART_JVM_DAEMON = "RESTART_JVM_DAEMON"
    ISOLATE_AND_FAILOVER = "ISOLATE_AND_FAILOVER"
    NO_OP = "NO_OP"


class RLStateVector(BaseModel):
    cpu_pct: float
    ram_pct: float
    jvm_heap_pct: float
    disk_io_pct: float
    gc_pause_ms: float
    consecutive_errors: int
    is_primary_namenode: bool
    unreplicated_blocks_count: int


class RewardComponents(BaseModel):
    mttr_delta_seconds: float
    cpu_recovery_score: float
    ram_recovery_score: float
    side_effect_penalty: float
    total_reward: float


class GuardrailValidation(BaseModel):
    is_safe: bool
    violated_invariant: Optional[str] = None
    explanation: str


class PolicyEpisodeRecord(BaseModel):
    episode_id: int
    iteration_number: int
    mean_reward: float
    policy_loss: float
    value_loss: float
    guardrail_violations: int
    mean_mttr_seconds: float


class RLIFOptimizationReport(BaseModel):
    optimizer_id: str
    generated_at: str
    total_episodes_trained: int
    initial_mean_mttr_seconds: float
    optimized_mean_mttr_seconds: float
    mttr_speedup_pct: float
    initial_mean_reward: float
    final_mean_reward: float
    reward_growth_pct: float
    guardrail_safety_violation_rate_pct: float
    optimal_action_distribution: Dict[str, float]
    episode_history: List[PolicyEpisodeRecord]
    certification_status: str = "NEURO_SYMBOLIC_POLICY_CONVERGED"
