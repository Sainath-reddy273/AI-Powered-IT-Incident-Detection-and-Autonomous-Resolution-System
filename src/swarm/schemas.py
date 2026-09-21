"""
Pydantic Schemas for Multi-Agent Swarm Triage & Dynamic Debate Protocol
======================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 21: Multi-Agent Collaborative Triage & Debate
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class AgentPersonaType(str, Enum):
    SRE_DIAGNOSTICIAN = "SRE_DIAGNOSTICIAN"
    STORAGE_SPECIALIST = "STORAGE_SPECIALIST"
    NETWORK_INSPECTOR = "NETWORK_INSPECTOR"
    SAFETY_AUDITOR = "SAFETY_AUDITOR"


class DebateRound(str, Enum):
    ROUND_1_INITIAL_DIAGNOSIS = "ROUND_1_INITIAL_DIAGNOSIS"
    ROUND_2_CROSS_CRITIQUE = "ROUND_2_CROSS_CRITIQUE"
    ROUND_3_FINAL_CONSENSUS = "ROUND_3_FINAL_CONSENSUS"


class AgentArgument(BaseModel):
    agent_persona: AgentPersonaType
    agent_name: str
    round_number: int
    diagnosis_hypothesis: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    primary_evidence_citations: List[str] = Field(default_factory=list)
    proposed_remediation_playbook: str
    risk_assessment: str
    critique_of_others: Optional[str] = None


class ConsensusVote(BaseModel):
    agent_persona: AgentPersonaType
    voted_root_cause: str
    voted_playbook: str
    confidence: float
    safety_approved: bool


class SwarmIncidentVerdict(BaseModel):
    incident_id: str
    block_id: str
    category: str
    debate_transcript: List[AgentArgument] = Field(default_factory=list)
    consensus_root_cause: str
    consensus_playbook: str
    consensus_confidence: float = Field(..., ge=0.0, le=1.0)
    safety_veto_exercised: bool = False
    execution_tier: str
    rationale_summary: str
    participating_agents: List[str] = Field(default_factory=list)
    consensus_converged: bool = True


class SwarmBenchmarkReport(BaseModel):
    total_incidents_triaged: int
    consensus_convergence_rate_pct: float
    avg_consensus_confidence: float
    safety_veto_compliance_pct: float
    single_agent_vs_swarm_agreement_pct: float
    hallucination_reduction_factor: float
    triaged_incidents: List[SwarmIncidentVerdict]
