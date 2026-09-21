"""
Phase 18 FastAPI Package Initialization
=======================================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from src.api.schemas import (
    HealthResponse,
    TelemetryIngestRequest,
    TelemetryIngestResponse,
    IncidentAnalyzeRequest,
    IncidentAnalyzeResponse,
    DossierResponse,
    RemediationExecuteRequest,
    RemediationExecuteResponse,
)
from src.api.routes import router

__all__ = [
    "HealthResponse",
    "TelemetryIngestRequest",
    "TelemetryIngestResponse",
    "IncidentAnalyzeRequest",
    "IncidentAnalyzeResponse",
    "DossierResponse",
    "RemediationExecuteRequest",
    "RemediationExecuteResponse",
    "router",
]
