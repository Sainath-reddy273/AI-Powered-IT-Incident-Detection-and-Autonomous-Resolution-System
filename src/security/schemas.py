"""
Pydantic Schemas for Quantum-Resistant Cryptography & Zero-Trust Enclave
========================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 27: Quantum-Resistant Security & Zero-Trust Enclave Engine
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class PQCAlgorithmSuite(str, Enum):
    CRYSTALS_DILITHIUM_KYBER = "CRYSTALS-Dilithium5+Kyber1024-Hybrid"
    FALCON_1024 = "Falcon-1024+ECDSA-P384"
    SPHINCS_PLUS = "SPHINCS+-SHA2-256s"


class PQCKeyPair(BaseModel):
    key_id: str
    algorithm: PQCAlgorithmSuite
    public_key_fingerprint: str
    key_generated_timestamp: str
    rotation_interval_hours: int = 24
    is_active: bool = True


class EphemeralTokenLease(BaseModel):
    token_id: str
    operator_or_agent: str
    target_action: str
    issued_at: str
    expires_at: str
    ttl_seconds: int = 900  # 15 minutes
    pqc_hybrid_signature: str
    is_valid_and_unexpired: bool = True


class EnclaveAttestationProof(BaseModel):
    enclave_id: str
    measurement_pcr0_hash: str
    memory_encryption_standard: str = "AES-XTS-256 (Secure Isolated Memory Enclave)"
    attestation_nonce: str
    attestation_signature: str
    hardware_root_of_trust_verified: bool = True
    enclave_status: str  # 'SECURE_ATTESTED', 'TAMPER_EVIDENT'


class QuantumSecuritySuiteReport(BaseModel):
    suite_id: str
    timestamp: str
    active_pqc_keypairs: List[PQCKeyPair]
    total_tokens_issued: int
    ephemeral_tokens: List[EphemeralTokenLease]
    enclave_attestation: EnclaveAttestationProof
    signature_verification_latency_ms: float
    anti_replay_defense_effective: bool = True
    defense_grade_security_certified: bool = True
