"""
PHASE 30: CAPSTONE RELEASE EVALUATOR & CERTIFIER
================================================
Runs automated release gate checks, verifies 30-phase completion,
and signs the enterprise production release package.
"""

from typing import Dict, Any
from pathlib import Path
from src.release.schemas import FinalReleaseManifest, PhaseCertificationStatus
from src.release.bundler import ProductionReleaseBundler


class CapstoneReleaseEvaluator:
    """Evaluates and certifies the entire capstone enterprise system."""

    def __init__(self, root_dir: Path = Path(".")):
        self.bundler = ProductionReleaseBundler(root_dir=root_dir)

    def execute_capstone_certification(self) -> FinalReleaseManifest:
        """Executes full verification, compiles checksums, and signs manifest."""
        manifest = self.bundler.build_release_manifest()

        failed_phases = [p for p in manifest.phase_records if p.status == PhaseCertificationStatus.FAILED]
        if failed_phases:
            failed_names = [f"Phase {p.phase_number}: {p.phase_name}" for p in failed_phases]
            raise RuntimeError(f"Capstone certification failed on phases: {failed_names}")

        return manifest
