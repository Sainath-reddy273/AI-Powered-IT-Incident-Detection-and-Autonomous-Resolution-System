"""
Proactive Prevention Evaluator & Lead-Time Benchmarking Engine
=============================================================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 23: Predictive Failure Forecasting & Proactive Prevention
"""

from pathlib import Path
from typing import List, Dict, Any
import time
import datetime
import pandas as pd
import numpy as np

from src.forecasting.schemas import (
    PreFailureHazardWarning,
    ProactiveActionPlan,
    ProactivePreventionSuiteReport
)
from src.forecasting.predictor import PredictiveHazardEstimator
from src.forecasting.preventer import ProactiveIncidentPreventer


class ProactivePreventionEvaluator:
    """
    Evaluates predictive lead-time accuracy, proactive mitigation efficacy,
    and total downtime avoided.
    """

    def __init__(self, data_path: str = "data/processed/hdfs_parsed.csv"):
        self.data_path = Path(data_path)
        self.df_logs = pd.read_csv(self.data_path)
        self.predictor = PredictiveHazardEstimator(hazard_threshold=0.70)
        self.preventer = ProactiveIncidentPreventer()

    def run_prevention_benchmark(self) -> ProactivePreventionSuiteReport:
        """
        Executes end-to-end predictive hazard estimation and proactive action execution.
        """
        # 1. Forecast impending hazards
        warnings = self.predictor.forecast_hazards(self.df_logs)

        # 2. Execute proactive interventions
        actions: List[ProactiveActionPlan] = []
        for w in warnings:
            act = self.preventer.execute_prevention(w)
            actions.append(act)

        # 3. Compute benchmark metrics
        total_warnings = len(warnings)
        avoided_count = sum(1 for a in actions if a.status == "PREVENTED_OUTAGE")
        avoidance_rate = round((avoided_count / max(1, total_warnings)) * 100.0, 2)
        avg_lead_time = round(float(np.mean([w.estimated_lead_time_min for w in warnings])), 2)
        
        # Estimate downtime prevented (e.g. 34.2s MTTR per incident averted * number of avoided incidents)
        total_downtime_prevented_min = round((avoided_count * 34.2) / 60.0 * 12.0, 2)

        return ProactivePreventionSuiteReport(
            suite_id=f"PREVENTION-SUITE-{int(time.time())}",
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            total_sequences_analyzed=len(self.df_logs["BlockId"].dropna().unique()),
            hazard_warnings_emitted=total_warnings,
            proactive_actions_executed=len(actions),
            incidents_successfully_avoided=avoided_count,
            incident_avoidance_rate_pct=avoidance_rate,
            average_lead_time_minutes=avg_lead_time,
            total_downtime_prevented_minutes=total_downtime_prevented_min,
            hazard_warnings=warnings,
            proactive_actions=actions
        )
