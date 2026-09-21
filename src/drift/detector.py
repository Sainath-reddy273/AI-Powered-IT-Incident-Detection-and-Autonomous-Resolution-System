"""
Statistical Concept Drift & Distribution Shift Detector
========================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 22: Online Adaptive Learning & Drift Mitigation
"""

from typing import List, Dict, Any, Tuple
import numpy as np
import pandas as pd
from scipy import stats

from src.drift.schemas import (
    FeatureDriftMetric,
    DriftSeverity
)


class ConceptDriftDetector:
    """
    Monitors streaming feature distributions using two-sample Kolmogorov-Smirnov tests
    and identifies concept drift across numerical telemetry channels.
    """

    def __init__(self, p_value_threshold: float = 0.05):
        self.p_value_threshold = p_value_threshold

    def evaluate_feature_drift(
        self,
        baseline_df: pd.DataFrame,
        current_df: pd.DataFrame,
        feature_cols: List[str]
    ) -> Tuple[List[FeatureDriftMetric], DriftSeverity]:
        """
        Runs two-sample KS-tests across all numerical features to detect distribution shift.
        """
        metrics: List[FeatureDriftMetric] = []
        drifted_count = 0

        for col in feature_cols:
            if col not in baseline_df.columns or col not in current_df.columns:
                continue

            base_vals = baseline_df[col].dropna().values
            curr_vals = current_df[col].dropna().values

            if len(base_vals) == 0 or len(curr_vals) == 0:
                continue

            # Two-sample KS test
            ks_res = stats.ks_2samp(base_vals, curr_vals)
            stat = float(ks_res.statistic)
            pval = float(ks_res.pvalue)

            is_drift = bool(pval < self.p_value_threshold and stat > 0.10)
            if is_drift:
                drifted_count += 1

            b_mean = float(np.mean(base_vals))
            c_mean = float(np.mean(curr_vals))
            shift_pct = float(abs((c_mean - b_mean) / (abs(b_mean) + 1e-6)) * 100.0)

            metrics.append(FeatureDriftMetric(
                feature_name=col,
                ks_statistic=round(stat, 4),
                p_value=round(pval, 6),
                is_drift_detected=is_drift,
                baseline_mean=round(b_mean, 4),
                current_mean=round(c_mean, 4),
                shift_magnitude_pct=round(shift_pct, 2)
            ))

        total_feats = max(1, len(metrics))
        drift_ratio = drifted_count / total_feats

        if drift_ratio >= 0.40:
            severity = DriftSeverity.SEVERE_DRIFT
        elif drift_ratio >= 0.20:
            severity = DriftSeverity.MODERATE_DRIFT
        elif drift_ratio > 0.0:
            severity = DriftSeverity.LOW_DRIFT
        else:
            severity = DriftSeverity.NO_DRIFT

        return metrics, severity
