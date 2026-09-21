"""
PHASE 28: SYNTHETIC CLUSTER WORKLOAD GENERATOR
==============================================
Generates multi-phase traffic waves, MapReduce shuffle storms,
diurnal workload spikes, and targeted anomaly injection schedules.
"""

from typing import Tuple, Dict
from src.twin.schemas import WorkloadProfile


class SyntheticWorkloadGenerator:
    """Orchestrates realistic multi-phase synthetic traffic schedules and failure patterns."""

    def __init__(self, total_ticks: int = 100):
        self.total_ticks = total_ticks

    def get_tick_workload(self, tick_index: int) -> Tuple[WorkloadProfile, float, Dict[str, str]]:
        """
        Returns:
            - profile: Current WorkloadProfile enum
            - multiplier: Load scaling factor (1.0 = baseline, 2.8 = peak surge)
            - anomaly_targets: Mapping of specific node_ids to injected anomaly types
        """
        # Phase 1: Baseline Normal (Ticks 0 - 20)
        if 0 <= tick_index <= 20:
            profile = WorkloadProfile.BASELINE_NORMAL
            multiplier = 1.0 + (tick_index * 0.01)
            anomaly_targets = {}

        # Phase 2: Diurnal Spike & Throughput Surge (Ticks 21 - 45)
        elif 21 <= tick_index <= 45:
            profile = WorkloadProfile.DIURNAL_SPIKE
            # Ramp up and peak at tick 35
            progress = (tick_index - 21) / 24.0
            multiplier = 1.4 + 1.5 * (1.0 - abs(progress - 0.5) * 2.0)  # Peaks at ~2.9
            anomaly_targets = {
                "cw-rack1-02": "SHUFFLE_STORM",
                "cw-rack2-05": "SHUFFLE_STORM"
            } if tick_index in range(28, 38) else {}

        # Phase 3: Heavy Shuffle Storm & Disk Saturation (Ticks 46 - 65)
        elif 46 <= tick_index <= 65:
            profile = WorkloadProfile.DISK_SATURATION_SPIKE
            multiplier = 2.1
            anomaly_targets = {
                "dn-rack2-03": "DISK_SATURATION",
                "dn-rack2-04": "DISK_SATURATION",
                "dn-rack3-01": "DISK_SATURATION"
            } if tick_index in range(48, 58) else {}

        # Phase 4: Memory Leak Cascade (Ticks 66 - 80)
        elif 66 <= tick_index <= 80:
            profile = WorkloadProfile.MEMORY_LEAK_CASCADE
            multiplier = 1.6
            anomaly_targets = {
                "cw-rack3-03": "MEMORY_LEAK",
                "cw-rack4-01": "MEMORY_LEAK",
                "dn-rack4-06": "MEMORY_LEAK"
            } if tick_index in range(68, 76) else {}

        # Phase 5: Autonomous Stabilization & Normalization (Ticks 81 - 100)
        else:
            profile = WorkloadProfile.AUTONOMOUS_STABILIZED
            multiplier = 1.05
            anomaly_targets = {}

        return profile, round(multiplier, 3), anomaly_targets
