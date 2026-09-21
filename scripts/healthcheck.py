"""
Production Healthcheck Probe Script
===================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 20: Enterprise Containerization & CI/CD
"""

import sys
import json
import argparse
from pathlib import Path


def perform_healthcheck(endpoint: str = None) -> int:
    status = {
        "status": "HEALTHY",
        "models_ready": False,
        "knowledge_base_ready": False,
        "streaming_ready": False,
        "vector_store_ready": False,
        "errors": []
    }

    # 1. Verify Model Artifacts
    model_paths = [
        Path("models/isolation_forest.pkl"),
        Path("models/scaler.pkl"),
        Path("models/incident_classifier.pkl")
    ]
    models_ok = all(p.exists() and p.stat().st_size > 0 for p in model_paths)
    status["models_ready"] = models_ok
    if not models_ok:
        status["errors"].append("Missing or empty model artifact(s)")

    # 2. Verify Knowledge Base & Playbooks
    kb_path = Path("data/knowledge_base/playbooks.json")
    status["knowledge_base_ready"] = kb_path.exists()
    if not status["knowledge_base_ready"]:
        status["errors"].append("Missing playbooks.json in knowledge base")

    # 3. Verify Streaming Artifacts
    stream_path = Path("data/predictions/streaming_alerts.json")
    status["streaming_ready"] = stream_path.exists()
    if not status["streaming_ready"]:
        status["errors"].append("Missing streaming_alerts.json")

    # 4. Verify Vector Store
    vec_path = Path("data/vector_store/vectors.npy")
    status["vector_store_ready"] = vec_path.exists()
    if not status["vector_store_ready"]:
        status["errors"].append("Missing vector_store/vectors.npy")

    # 5. Overall Health Determination
    if status["errors"]:
        status["status"] = "DEGRADED"
        print(json.dumps(status, indent=2))
        return 1

    print(json.dumps(status, indent=2))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AIOps Healthcheck Probe")
    parser.add_argument("--endpoint", type=str, default=None, help="Optional HTTP endpoint URL")
    args = parser.parse_args()

    exit_code = perform_healthcheck(args.endpoint)
    sys.exit(exit_code)
