"""
Phase 23: Predictive Failure Forecasting & Proactive Prevention Package
=======================================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from src.forecasting.schemas import (
    FailureRiskChannel,
    PreFailureHazardWarning,
    ProactiveActionPlan,
    ProactivePreventionSuiteReport
)
from src.forecasting.predictor import PredictiveHazardEstimator
from src.forecasting.preventer import ProactiveIncidentPreventer
from src.forecasting.evaluator import ProactivePreventionEvaluator

__all__ = [
    "FailureRiskChannel",
    "PreFailureHazardWarning",
    "ProactiveActionPlan",
    "ProactivePreventionSuiteReport",
    "PredictiveHazardEstimator",
    "ProactiveIncidentPreventer",
    "ProactivePreventionEvaluator"
]
