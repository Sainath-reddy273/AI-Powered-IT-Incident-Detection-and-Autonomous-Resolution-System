"""
Immutable Cryptographic Audit Ledger Engine
===========================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 24: Multi-Tenant Federation, Global SLOs & Compliance
"""

import hashlib
import json
from typing import List, Dict, Any, Tuple
import datetime

from src.governance.schemas import CryptographicAuditBlock


class CryptographicAuditLedger:
    """
    Constructs an immutable SHA-256 blockchain-style audit ledger recording
    every detection, debate, approval, and execution event for SOC-2 compliance.
    """

    def __init__(self):
        self.chain: List[CryptographicAuditBlock] = []
        self._initialize_genesis_block()

    def _hash_payload(self, data: str) -> str:
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    def _initialize_genesis_block(self):
        genesis_time = "2026-09-21T00:00:00Z"
        payload_hash = self._hash_payload("GENESIS_GOVERNANCE_LEDGER_AIOPS_CORE")
        prev_hash = "0" * 64
        current_hash = self._hash_payload(f"0:{genesis_time}:GENESIS:NONE:SYSTEM:{payload_hash}:{prev_hash}")

        genesis_block = CryptographicAuditBlock(
            block_index=0,
            timestamp=genesis_time,
            event_type="GENESIS_BLOCK",
            incident_id="INC-GENESIS-0000",
            operator_or_agent="AIOps-Governance-Core",
            action_payload_hash=payload_hash,
            previous_block_hash=prev_hash,
            current_block_hash=current_hash,
            is_signature_valid=True
        )
        self.chain.append(genesis_block)

    def append_audit_event(
        self,
        event_type: str,
        incident_id: str,
        operator_or_agent: str,
        payload_data: Dict[str, Any]
    ) -> CryptographicAuditBlock:
        """
        Appends an event to the ledger with SHA-256 cryptographic linkage to previous block.
        """
        prev_block = self.chain[-1]
        block_idx = len(self.chain)
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        payload_str = json.dumps(payload_data, sort_keys=True)
        payload_hash = self._hash_payload(payload_str)
        
        current_hash = self._hash_payload(
            f"{block_idx}:{ts}:{event_type}:{incident_id}:{operator_or_agent}:{payload_hash}:{prev_block.current_block_hash}"
        )

        block = CryptographicAuditBlock(
            block_index=block_idx,
            timestamp=ts,
            event_type=event_type,
            incident_id=incident_id,
            operator_or_agent=operator_or_agent,
            action_payload_hash=payload_hash,
            previous_block_hash=prev_block.current_block_hash,
            current_block_hash=current_hash,
            is_signature_valid=True
        )
        self.chain.append(block)
        return block

    def verify_chain_integrity(self) -> Tuple[bool, List[str]]:
        """
        Traverses the entire cryptographic ledger to verify hash linkages and tamper-evidence.
        """
        errors = []
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]

            if curr.previous_block_hash != prev.current_block_hash:
                errors.append(f"Broken hash link at block {i}: expected {prev.current_block_hash}, got {curr.previous_block_hash}")

            recomputed_hash = self._hash_payload(
                f"{curr.block_index}:{curr.timestamp}:{curr.event_type}:{curr.incident_id}:{curr.operator_or_agent}:{curr.action_payload_hash}:{curr.previous_block_hash}"
            )
            if curr.current_block_hash != recomputed_hash:
                errors.append(f"Invalid block hash at block {i}")

        return (len(errors) == 0), errors
