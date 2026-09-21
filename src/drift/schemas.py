"""
Pydantic Schemas for Online Adaptive Learning & Real-Time Drift Mitigation
========================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 22: Online Adaptive Learning & Drift Mitigation
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class DriftSeverity(str, Enum):
    NO_DRIFT = "NO_DRIFT"
    LOW_DRIFT = "LOW_DRIFT"
    MODERATE_DRIFT = "MODERATE_DRIFT"
    SEVERE_DRIFT = "SEVERE_DRIFT"


class FeatureDriftMetric(BaseModel):
    feature_name: str
    ks_statistic: float
    p_value: float
    is_drift_detected: bool
    baseline_mean: float
    current_mean: float
    shift_magnitude_pct: float


class OperatorFeedbackRecord(BaseModel):
    feedback_id: str
    incident_id: str
    operator_id: str
    predicted_label: str
    corrected_label: str
    predicted_playbook: str
    corrected_playbook: str
    feedback_timestamp: str
    confidence_weight: float = 1.0


class CanaryModelEvaluation(BaseModel):
    canary_id: str
    baseline_f1_on_drifted_data: float
    canary_f1_on_drifted_data: float
    accuracy_lift_pct: float
    false_positive_reduction_pct: float
    dynamic_threshold_old: float
    dynamic_threshold_new: float
    promotion_decision: str  # 'PROMOTED_TO_PRODUCTION', 'REJECTED'


class DriftMitigationSuiteReport(BaseModel):
    suite_id: str
    timestamp: str
    total_features_monitored: int
    drifted_features_count: int
    overall_drift_severity: DriftSeverity
    p_value_threshold: float
    operator_feedbacks_ingested: int
    canary_evaluation: CanaryModelEvaluation
    feature_drift_metrics: List[FeatureDriftMetric]
    system_adaptation_status: str
