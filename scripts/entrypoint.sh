#!/usr/bin/env bash
# ==============================================================================
# Container Entrypoint Dispatcher for AIOps Incident Detection & Resolution System
# ==============================================================================
set -e

SERVICE_NAME="${1:-api}"

echo "================================================================================"
echo "Starting AIOps Incident Detection & Autonomous Resolution System: ${SERVICE_NAME}"
echo "================================================================================"

case "${SERVICE_NAME}" in
    api)
        echo "Launching FastAPI Production Server on port 8000..."
        exec python api_server.py
        ;;
    dashboard)
        echo "Launching Streamlit Mission Control UI on port 8501..."
        exec streamlit run app.py --server.port=8501 --server.address=0.0.0.0
        ;;
    streaming)
        echo "Launching Real-Time Streaming Ingestion Worker..."
        exec python src/streaming_pipeline.py
        ;;
    chaos)
        echo "Launching Chaos Engineering Prober..."
        exec python src/chaos_pipeline.py
        ;;
    verify)
        echo "Running Master Verification Suite across all 20 Phases..."
        exec python verify_all_phases.py
        ;;
    *)
        echo "Executing custom command: $@"
        exec "$@"
        ;;
esac
