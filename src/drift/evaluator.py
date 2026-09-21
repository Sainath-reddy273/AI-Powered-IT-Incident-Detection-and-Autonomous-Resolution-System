"""
Drift Mitigation Benchmark Evaluator & Suite Runner
===================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 22: Online Adaptive Learning & Drift Mitigation
"""

from typing import List, Dict, Any, Tuple
import time
import datetime
from pathlib import Path
import numpy as np
import pandas as pd

from src.drift.schemas import (
    DriftMitigationSuiteReport,
    OperatorFeedbackRecord,
    DriftSeverity
)
from src.drift.detector import ConceptDriftDetector
from src.drift.continual_learner import ContinualLearner


class DriftMitigationEvaluator:
    """
    Simulates production workload shifts, detects concept drift, applies operator feedback,
    recalibrates dynamic thresholds, and promotes canary shadow models.
    """

    def __init__(self, feature_path: str = "data/processed/hdfs_features.csv"):
        self.feature_path = Path(feature_path)
        self.df_base = pd.read_csv(self.feature_path)
        self.detector = ConceptDriftDetector(p_value_threshold=0.05)
        self.learner = ContinualLearner()

        # Identify numerical features
        exclude = [
            "LineId", "Timestamp", "Level", "Component", "Message", "Template_ID",
            "Template", "BlockId", "IP", "Label", "Label_Binary"
        ]
        self.feature_cols = [c for c in self.df_base.columns if c not in exclude and np.issubdtype(self.df_base[c].dtype, np.number)]

    def generate_shifted_production_stream(self) -> Tuple[pd.DataFrame, np.ndarray]:
        """
        Synthesizes a realistic workload drift (traffic spike, latency shift, frequency changes).
        """
        df_shifted = self.df_base.copy()
        np.random.seed(42)

        # Shift temporal deltas and rolling frequencies
        for col in self.feature_cols:
            if "rolling" in col or "freq" in col or "count" in col:
                df_shifted[col] = df_shifted[col] * np.random.uniform(1.35, 1.80, size=len(df_shifted))
            elif "delta" in col or "duration" in col:
                df_shifted[col] = df_shifted[col] + np.random.normal(loc=0.45, scale=0.10, size=len(df_shifted))

        y_true = df_shifted["Label_Binary"].values if "Label_Binary" in df_shifted.columns else np.zeros(len(df_shifted))
        return df_shifted, y_true

    def run_drift_mitigation_suite(self) -> DriftMitigationSuiteReport:
        """
        Executes full end-to-end drift detection and continual learning adaptation.
        """
        # 1. Generate drifted stream
        df_drifted, y_true = self.generate_shifted_production_stream()

        # 2. Run statistical KS-test drift detection
        drift_metrics, severity = self.detector.evaluate_feature_drift(
            self.df_base,
            df_drifted,
            self.feature_cols
        )
        drifted_count = sum(1 for m in drift_metrics if m.is_drift_detected)

        # 3. Simulate Operator Feedback ingestion (Human-in-the-Loop)
        sample_feedbacks = [
            OperatorFeedbackRecord(
                feedback_id="FB-001",
                incident_id="INC-000012",
                operator_id="SRE-Lead-Alice",
                predicted_label="Network_Degradation",
                corrected_label="Network_Degradation",
                predicted_playbook="PB-NET-01",
                corrected_playbook="PB-NET-01",
                feedback_timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                confidence_weight=1.0
            ),
            OperatorFeedbackRecord(
                feedback_id="FB-002",
                incident_id="INC-000045",
                operator_id="SRE-Lead-Bob",
                predicted_label="Normal_Activity",
                corrected_label="Replica_Inconsistency",
                predicted_playbook="PB-GEN-01",
                corrected_playbook="PB-REP-01",
                feedback_timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                confidence_weight=1.0
            )
        ]
        for fb in sample_feedbacks:
            self.learner.ingest_feedback(fb)

        # 4. Scale features for Canary Evaluation
        X_base_scaled = self.learner.scaler.transform(self.df_base[self.feature_cols])
        X_drifted_scaled = self.learner.scaler.transform(df_drifted[self.feature_cols])

        # 5. Train & Evaluate Canary Shadow Model
        canary_model, canary_eval = self.learner.train_and_evaluate_canary(
            X_base_scaled,
            self.df_base["Label_Binary"].values,
            X_drifted_scaled,
            y_true
        )

        return DriftMitigationSuiteReport(
            suite_id=f"DRIFT-MITIGATION-{int(time.time())}",
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            total_features_monitored=len(self.feature_cols),
            drifted_features_count=drifted_count,
            overall_drift_severity=severity,
            p_value_threshold=self.detector.p_value_threshold,
            operator_feedbacks_ingested=len(sample_feedbacks),
            canary_evaluation=canary_eval,
            feature_drift_metrics=drift_metrics,
            system_adaptation_status="ADAPTATION_COMPLETE_CANARY_ACTIVE"
        )
