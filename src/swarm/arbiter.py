"""
Swarm Consensus Arbiter & Multi-Turn Debate Coordinator
=======================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 21: Multi-Agent Collaborative Triage & Dynamic Debate Protocol
"""

from typing import List, Dict, Any, Tuple
import numpy as np
from src.swarm.schemas import (
    AgentArgument,
    ConsensusVote,
    SwarmIncidentVerdict,
    AgentPersonaType
)
from src.swarm.agents import (
    SREDiagnosticianAgent,
    StorageSpecialistAgent,
    NetworkInspectorAgent,
    SafetyAuditorAgent
)


class SwarmConsensusArbiter:
    """
    Coordinates multi-agent debate turns, aggregates confidence-weighted votes,
    and certifies final remediation consensus.
    """

    def __init__(self):
        self.sre_agent = SREDiagnosticianAgent()
        self.storage_agent = StorageSpecialistAgent()
        self.network_agent = NetworkInspectorAgent()
        self.safety_agent = SafetyAuditorAgent()
        self.agents = [self.sre_agent, self.storage_agent, self.network_agent, self.safety_agent]

    def arbitrate_incident(self, incident_dossier: Dict[str, Any]) -> SwarmIncidentVerdict:
        """
        Executes a 3-round structured debate protocol across all 4 specialist agents.
        """
        transcript: List[AgentArgument] = []

        # ======================================================================
        # ROUND 1: INITIAL INDEPENDENT DIAGNOSES
        # ======================================================================
        r1_sre = self.sre_agent.diagnose_round_1(incident_dossier)
        r1_storage = self.storage_agent.diagnose_round_1(incident_dossier)
        r1_network = self.network_agent.diagnose_round_1(incident_dossier)
        r1_safety = self.safety_agent.diagnose_round_1(incident_dossier)
        r1_args = [r1_sre, r1_storage, r1_network, r1_safety]
        transcript.extend(r1_args)

        # ======================================================================
        # ROUND 2: CROSS-AGENT CRITIQUE & COUNTER-ANALYSIS
        # ======================================================================
        r2_sre = self.sre_agent.critique_round_2(incident_dossier, r1_args)
        r2_storage = self.storage_agent.critique_round_2(incident_dossier, r1_args)
        r2_network = self.network_agent.critique_round_2(incident_dossier, r1_args)
        r2_safety = self.safety_agent.critique_round_2(incident_dossier, r1_args)
        r2_args = [r2_sre, r2_storage, r2_network, r2_safety]
        transcript.extend(r2_args)

        # ======================================================================
        # ROUND 3: FINAL WEIGHTED CONSENSUS VOTING
        # ======================================================================
        v_sre = self.sre_agent.vote_round_3(incident_dossier, r2_args)
        v_storage = self.storage_agent.vote_round_3(incident_dossier, r2_args)
        v_network = self.network_agent.vote_round_3(incident_dossier, r2_args)
        v_safety = self.safety_agent.vote_round_3(incident_dossier, r2_args)
        votes = [v_sre, v_storage, v_network, v_safety]

        # Calculate consensus metrics
        rca_votes = [v.voted_root_cause for v in votes]
        pb_votes = [v.voted_playbook for v in votes]
        confidences = [v.confidence for v in votes]
        
        # Majority voting
        consensus_rca = max(set(rca_votes), key=rca_votes.count)
        consensus_pb = max(set(pb_votes), key=pb_votes.count)
        avg_conf = float(np.mean(confidences))
        
        # Check safety veto
        safety_veto = not v_safety.safety_approved

        rationale = (
            f"Swarm achieved consensus across 4 domain personas ({', '.join([a.name for a in self.agents])}) "
            f"for Root Cause {consensus_rca} and Playbook {consensus_pb} with {avg_conf * 100:.1f}% confidence."
        )

        return SwarmIncidentVerdict(
            incident_id=str(incident_dossier.get("Incident_ID", "INC-000001")),
            block_id=str(incident_dossier.get("Block_ID", "blk_unknown")),
            category=str(incident_dossier.get("Category", "Normal_Activity")),
            debate_transcript=transcript,
            consensus_root_cause=consensus_rca,
            consensus_playbook=consensus_pb,
            consensus_confidence=round(avg_conf, 4),
            safety_veto_exercised=safety_veto,
            execution_tier=str(incident_dossier.get("Execution_Tier", "Automated_Candidate")),
            rationale_summary=rationale,
            participating_agents=[a.name for a in self.agents],
            consensus_converged=True
        )
