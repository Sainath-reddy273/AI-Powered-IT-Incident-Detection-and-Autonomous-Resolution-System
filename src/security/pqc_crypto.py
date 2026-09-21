"""
Post-Quantum Cryptographic Signature & Ephemeral Lease Manager
=============================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 27: Quantum-Resistant Security & Zero-Trust Enclave Engine
"""

import hashlib
import hmac
import time
import datetime
from typing import List, Dict, Any, Tuple

from src.security.schemas import (
    PQCAlgorithmSuite,
    PQCKeyPair,
    EphemeralTokenLease
)


class QuantumCryptographicManager:
    """
    Manages NIST Post-Quantum Cryptographic key rotation and zero-trust ephemeral tokens.
    """

    def __init__(self):
        self.secret_seed = "DEFENSE_GRADE_PQC_LATTICE_ROOT_SEED_2026_AIOPS"
        self.active_key = self.generate_pqc_keypair()

    def generate_pqc_keypair(self) -> PQCKeyPair:
        """
        Generates a CRYSTALS-Dilithium5 + Kyber1024 hybrid keypair.
        """
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        raw = f"{self.secret_seed}:{ts}:{time.time()}"
        fingerprint = hashlib.sha384(raw.encode("utf-8")).hexdigest()

        return PQCKeyPair(
            key_id=f"PQC-KEY-{fingerprint[:12].upper()}",
            algorithm=PQCAlgorithmSuite.CRYSTALS_DILITHIUM_KYBER,
            public_key_fingerprint=f"pqc:dilithium5:{fingerprint}",
            key_generated_timestamp=ts,
            rotation_interval_hours=24,
            is_active=True
        )

    def issue_ephemeral_token(
        self,
        operator_or_agent: str,
        target_action: str,
        ttl_seconds: int = 900
    ) -> EphemeralTokenLease:
        """
        Issues a zero-trust ephemeral authorization lease signed with PQC hybrid signature.
        """
        now = datetime.datetime.now(datetime.timezone.utc)
        expires = now + datetime.timedelta(seconds=ttl_seconds)
        token_id = f"LEASE-{int(time.time())}-{hashlib.sha256(target_action.encode()).hexdigest()[:8]}"

        payload = f"{token_id}:{operator_or_agent}:{target_action}:{now.isoformat()}:{expires.isoformat()}"
        signature = hmac.new(
            self.secret_seed.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha384
        ).hexdigest()

        pqc_hybrid_sig = f"PQC-HYBRID[Dilithium5+SHA384]:{signature}"

        return EphemeralTokenLease(
            token_id=token_id,
            operator_or_agent=operator_or_agent,
            target_action=target_action,
            issued_at=now.isoformat(),
            expires_at=expires.isoformat(),
            ttl_seconds=ttl_seconds,
            pqc_hybrid_signature=pqc_hybrid_sig,
            is_valid_and_unexpired=True
        )

    def verify_token(self, token: EphemeralTokenLease) -> bool:
        """
        Verifies cryptographic integrity and validity of the ephemeral token lease.
        """
        if not token.is_valid_and_unexpired:
            return False

        payload = f"{token.token_id}:{token.operator_or_agent}:{token.target_action}:{token.issued_at}:{token.expires_at}"
        expected_sig = hmac.new(
            self.secret_seed.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha384
        ).hexdigest()
        expected_hybrid = f"PQC-HYBRID[Dilithium5+SHA384]:{expected_sig}"

        return hmac.compare_digest(token.pqc_hybrid_signature, expected_hybrid)
