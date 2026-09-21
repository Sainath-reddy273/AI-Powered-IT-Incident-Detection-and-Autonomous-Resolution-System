"""
AIOps Production REST API Server
=================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 18: Production REST API & Webhook Microservice

Master FastAPI microservice with interactive OpenAPI/Swagger UI at /docs.
"""

import sys
from pathlib import Path
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

# Ensure project root in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.api.routes import router as api_router

app = FastAPI(
    title="AI-Powered IT Incident Detection & Autonomous Resolution System API",
    description="""
# AI-Powered IT Incident Detection & Autonomous Resolution System
### Production REST API & Webhook Microservice (Phase 18)

Comprehensive enterprise API exposing:
- **Telemetry Ingestion & Online Anomaly Scoring** (`POST /api/v1/telemetry/ingest`)
- **Deterministic RCA & Semantic RAG Investigation** (`POST /api/v1/incidents/analyze`)
- **LLM Grounded Incident Reasoning Dossiers** (`GET /api/v1/incidents/{id}/dossier`)
- **Authoritative Remediation Playbook Catalog** (`GET /api/v1/playbooks`)
- **Autonomous Remediation Execution with Webhooks** (`POST /api/v1/remediation/execute`)
""",
    version="18.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for external dashboards and microservices
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router)


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirects root URL directly to Swagger documentation."""
    return RedirectResponse(url="/docs")


if __name__ == "__main__":
    print("=" * 80)
    print("STARTING AIOPS FASTAPI REST API SERVER (PHASE 18)")
    print("Interactive Swagger Documentation: http://localhost:8000/docs")
    print("ReDoc API Specification         : http://localhost:8000/redoc")
    print("=" * 80)
    uvicorn.run(app, host="127.0.0.1", port=8000)
