"""
Dashboard Helpers & Data Access Layer (Unified All-Phase Edition)
=================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 29: Next-Gen Streamlit Enterprise Mission Control Command Center

Provides fast, cached loading of datasets, models, Swarm debaters, Geo-Mesh topology,
Post-Quantum cryptographic vaults, Digital Twin cluster state, and Audit Ledgers.
"""

import sys
import site
from pathlib import Path
import json
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np

# Ensure all site-packages (including user-installed packages) are in sys.path
for p in site.getsitepackages() + [site.getusersitepackages()]:
    if p and p not in sys.path:
        sys.path.insert(0, p)

from src.rag.vector_store import LocalVectorStore
from src.rag.retriever import IncidentRetriever
from src.autonomous_agent.sandbox import VirtualHDFSCluster, CommandSandbox
from src.autonomous_agent.agent import AutonomousRemediationAgent
from src.remediation.catalog import PLAYBOOK_CATALOG


def load_all_dashboard_data(base_dir: str = ".") -> Dict[str, Any]:
    """Loads and caches all pipeline artifacts across Phases 1 through 28."""
    root = Path(base_dir)

    def load_json_safe(path: Path) -> Any:
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def load_csv_safe(path: Path) -> pd.DataFrame:
        if path.exists():
            try:
                return pd.read_csv(path)
            except Exception:
                return pd.DataFrame()
        return pd.DataFrame()

    # 1. Base Data & Parsing (Phases 1-6)
    df_clean = load_csv_safe(root / "cleaned_hdfs_logs.csv")
    df_parsed = load_csv_safe(root / "data/processed/hdfs_parsed.csv")
    df_templates = load_csv_safe(root / "data/processed/hdfs_templates.csv")
    df_features = load_csv_safe(root / "data/processed/hdfs_features.csv")

    # 2. Phase 8 Anomaly Detection
    df_anomaly = load_csv_safe(root / "data/predictions/hdfs_anomaly_predictions.csv")

    # 3. Phase 9 Incident Classification
    df_classifier = load_csv_safe(root / "data/predictions/incident_classification_predictions.csv")

    # 4. Phase 10 RCA
    df_rca = load_csv_safe(root / "data/predictions/root_cause_analysis.csv")

    # 5. Phase 13 LLM Reasoning
    df_reasoning = load_csv_safe(root / "data/predictions/llm_incident_reasoning.csv")
    raw_reasoning = load_json_safe(root / "data/predictions/llm_incident_reasoning.json")

    # 6. Phase 14 Recommendations
    df_recommendations = load_csv_safe(root / "data/predictions/resolution_recommendations.csv")
    raw_recommendations = load_json_safe(root / "data/predictions/resolution_recommendations.json")

    # 7. Phase 15 Autonomous Remediation
    df_remediation = load_csv_safe(root / "data/predictions/autonomous_remediation_results.csv")
    raw_remediation = load_json_safe(root / "data/predictions/autonomous_remediation_results.json")

    # 8. Phase 17 Streaming Alerts
    df_streaming = load_csv_safe(root / "data/predictions/streaming_alerts.csv")
    raw_streaming = load_json_safe(root / "data/predictions/streaming_alerts.json")

    # 9. Phase 19 Chaos Engineering
    df_chaos = load_csv_safe(root / "data/predictions/chaos_resilience_results.csv")
    raw_chaos = load_json_safe(root / "data/predictions/chaos_resilience_results.json")

    # 10. Phase 21 Multi-Agent Swarm Triage
    df_swarm = load_csv_safe(root / "data/predictions/swarm_triage_results.csv")
    raw_swarm = load_json_safe(root / "data/predictions/swarm_triage_results.json")

    # 11. Phase 22 Drift Mitigation
    df_drift = load_csv_safe(root / "data/predictions/drift_mitigation_results.csv")
    raw_drift = load_json_safe(root / "data/predictions/drift_mitigation_results.json")

    # 12. Phase 23 Predictive Forecasting
    df_forecasting = load_csv_safe(root / "data/predictions/proactive_prevention_results.csv")
    raw_forecasting = load_json_safe(root / "data/predictions/proactive_prevention_results.json")

    # 13. Phase 24 Multi-Tenant Governance & Audit Ledger
    df_governance = load_csv_safe(root / "data/predictions/governance_compliance_results.csv")
    raw_governance = load_json_safe(root / "data/predictions/governance_compliance_results.json")

    # 14. Phase 25 Capstone Post-Mortems
    raw_capstone = load_json_safe(root / "data/predictions/capstone_executive_results.json")
    post_mortem_dir = root / "data/reports/post_mortems"
    post_mortems = {}
    if post_mortem_dir.exists():
        for p in post_mortem_dir.glob("*.md"):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    post_mortems[p.stem] = f.read()
            except Exception:
                pass

    # 15. Phase 26 Multi-Cloud Mesh & Geo-Failover
    df_mesh = load_csv_safe(root / "data/predictions/geo_mesh_failover_results.csv")
    raw_mesh = load_json_safe(root / "data/predictions/geo_mesh_failover_results.json")

    # 16. Phase 27 Quantum-Resistant Security
    df_security = load_csv_safe(root / "data/predictions/quantum_security_attestation_results.csv")
    raw_security = load_json_safe(root / "data/predictions/quantum_security_attestation_results.json")

    # 17. Phase 28 Digital Twin Cluster Simulation
    df_twin = load_csv_safe(root / "data/predictions/digital_twin_simulation_results.csv")
    raw_twin = load_json_safe(root / "data/predictions/digital_twin_simulation_results.json")

    # 18. RAG Retriever
    vs_dir = root / "data/vector_store"
    retriever = None
    if (vs_dir / "vectors.npy").exists():
        try:
            vs = LocalVectorStore.load(str(vs_dir))
            retriever = IncidentRetriever(vector_store=vs, default_top_k=5)
        except Exception:
            retriever = None

    # 19. Autonomous Agent
    cluster = VirtualHDFSCluster()
    sandbox = CommandSandbox(cluster=cluster)
    agent = AutonomousRemediationAgent(sandbox=sandbox)

    return {
        "df_clean": df_clean,
        "df_parsed": df_parsed,
        "df_templates": df_templates,
        "df_features": df_features,
        "df_anomaly": df_anomaly,
        "df_classifier": df_classifier,
        "df_rca": df_rca,
        "df_reasoning": df_reasoning,
        "raw_reasoning": raw_reasoning,
        "df_recommendations": df_recommendations,
        "raw_recommendations": raw_recommendations,
        "df_remediation": df_remediation,
        "raw_remediation": raw_remediation,
        "df_streaming": df_streaming,
        "raw_streaming": raw_streaming,
        "df_chaos": df_chaos,
        "raw_chaos": raw_chaos,
        "df_swarm": df_swarm,
        "raw_swarm": raw_swarm,
        "df_drift": df_drift,
        "raw_drift": raw_drift,
        "df_forecasting": df_forecasting,
        "raw_forecasting": raw_forecasting,
        "df_governance": df_governance,
        "raw_governance": raw_governance,
        "raw_capstone": raw_capstone,
        "post_mortems": post_mortems,
        "df_mesh": df_mesh,
        "raw_mesh": raw_mesh,
        "df_security": df_security,
        "raw_security": raw_security,
        "df_twin": df_twin,
        "raw_twin": raw_twin,
        "retriever": retriever,
        "agent": agent,
        "playbooks": PLAYBOOK_CATALOG
    }
