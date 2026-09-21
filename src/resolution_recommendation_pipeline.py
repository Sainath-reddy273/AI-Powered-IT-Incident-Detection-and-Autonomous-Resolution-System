"""
PHASE 14: RESOLUTION RECOMMENDATION ENGINE PIPELINE
===================================================
AI-Powered IT Incident Detection & Autonomous Resolution System

Maps synthesized incident dossiers (Phase 13) to authoritative remediation playbooks,
evaluates safety gates and execution tiers, and generates parameterized resolution plans.
"""

import sys
import json
from pathlib import Path
import pandas as pd
import numpy as np

# Ensure project root in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.remediation.catalog import save_playbook_catalog, PLAYBOOK_CATALOG
from src.remediation.recommender import ResolutionRecommender
from src.remediation.evaluator import evaluate_recommendation_suite


def run_phase14_pipeline():
    print("=" * 80)
    print("PHASE 14: RESOLUTION RECOMMENDATION ENGINE PIPELINE")
    print("AI-Powered IT Incident Detection & Autonomous Resolution System")
    print("=" * 80)

    # --------------------------------------------------------------------------
    # 1. PERSIST & LOAD PLAYBOOK CATALOG
    # --------------------------------------------------------------------------
    print("\n[STEP 14.1] Initializing & Persisting Remediation Playbook Catalog...")
    kb_dir = Path("data") / "knowledge_base"
    kb_dir.mkdir(parents=True, exist_ok=True)
    pb_json_path = str(kb_dir / "playbooks.json")
    pb_csv_path = str(kb_dir / "playbooks.csv")
    
    save_playbook_catalog(output_json_path=pb_json_path, output_csv_path=pb_csv_path)
    print(f"  [x] Catalog Saved: {pb_json_path} ({len(PLAYBOOK_CATALOG)} playbooks)")
    print(f"  [x] Catalog Saved: {pb_csv_path}")

    # --------------------------------------------------------------------------
    # 2. LOAD PHASE 13 INCIDENT REASONING DOSSIERS
    # --------------------------------------------------------------------------
    print("\n[STEP 14.2] Loading Phase 13 Incident Reasoning Dossiers...")
    json_path = Path("data") / "predictions" / "llm_incident_reasoning.json"
    assert json_path.exists(), "llm_incident_reasoning.json missing! Run Phase 13 first."
    
    with open(json_path, "r", encoding="utf-8") as f:
        incidents_data = json.load(f)
    print(f"  Loaded Incidents : {len(incidents_data):,} dossiers")

    # --------------------------------------------------------------------------
    # 3. GENERATE RESOLUTION RECOMMENDATIONS
    # --------------------------------------------------------------------------
    print("\n[STEP 14.3] Matching & Ranking Playbooks for All Incidents...")
    recommender = ResolutionRecommender(catalog=PLAYBOOK_CATALOG)
    recommendations = recommender.recommend_batch(incidents_data)
    print(f"  Generated Recommendations: {len(recommendations):,} resolution plans")

    # --------------------------------------------------------------------------
    # 4. RUN EVALUATION & SAFETY BENCHMARKS
    # --------------------------------------------------------------------------
    print("\n[STEP 14.4] Running Evaluation & Safety Policy Benchmarks...")
    eval_metrics = evaluate_recommendation_suite(
        recommendations=recommendations,
        raw_incidents=incidents_data
    )

    print(f"  • Playbook Coverage Rate   : {eval_metrics['Playbook_Coverage_Rate'] * 100:.2f}% (Target: 100%)")
    print(f"  • Average Match Score      : {eval_metrics['Avg_Match_Score'] * 100:.2f}%")
    print(f"  • Min Match Score          : {eval_metrics['Min_Match_Score'] * 100:.2f}%")
    print(f"  • Safety Policy Compliance : {eval_metrics['Safety_Policy_Compliance'] * 100:.2f}% (Target: 100%)")
    print(f"  • Safety Violations        : {eval_metrics['Safety_Violations_Detected']}")

    print("\n  Playbook Allocation Breakdown:")
    for pb_id, count in eval_metrics["Playbook_Distribution"].items():
        print(f"    - {pb_id:<12}: {count:>4} ({count / len(recommendations) * 100:.1f}%)")

    print("\n  Execution Tier Breakdown:")
    for tier, count in eval_metrics["Execution_Tier_Distribution"].items():
        print(f"    - {tier:<26}: {count:>4} ({count / len(recommendations) * 100:.1f}%)")

    # --------------------------------------------------------------------------
    # 5. PERSIST PREDICTIONS & AUDIT REPORT
    # --------------------------------------------------------------------------
    print("\n[STEP 14.5] Persisting Recommendations & Audit Report...")
    pred_dir = Path("data") / "predictions"
    pred_dir.mkdir(parents=True, exist_ok=True)

    # Save JSON
    rec_json_path = pred_dir / "resolution_recommendations.json"
    raw_rec_data = [r.to_dict() for r in recommendations]
    with open(rec_json_path, "w", encoding="utf-8") as f:
        json.dump(raw_rec_data, f, indent=2)
    print(f"  [x] Saved Full JSON  : {rec_json_path} ({rec_json_path.stat().st_size:,} bytes)")

    # Save Tabular CSV
    csv_rows = []
    for r in recommendations:
        csv_rows.append({
            "Recommendation_ID": r.recommendation_id,
            "Incident_ID": r.incident_id,
            "Candidate_ID": r.source_candidate_id,
            "BlockId": r.block_id,
            "Incident_Category": r.incident_category,
            "Synthesized_Root_Cause": r.synthesized_root_cause,
            "Primary_Playbook_ID": r.primary_playbook_id,
            "Primary_Playbook_Name": r.primary_playbook_name,
            "Match_Score": r.match_score,
            "Secondary_Playbook_ID": r.secondary_playbook_id,
            "Risk_Level": r.risk_level,
            "Execution_Tier": r.execution_tier,
            "Action_Commands": " && ".join(r.action_commands),
            "Rollback_Commands": " && ".join(r.rollback_commands),
            "Safety_Preconditions": "; ".join(r.safety_preconditions),
            "Automated_Execution_Eligible": r.automated_execution_eligible,
            "Estimated_Recovery_Time_Sec": r.estimated_recovery_time_sec,
            "Recommendation_Timestamp": r.recommendation_timestamp
        })
    df_out = pd.DataFrame(csv_rows)
    rec_csv_path = pred_dir / "resolution_recommendations.csv"
    df_out.to_csv(rec_csv_path, index=False)
    print(f"  [x] Saved Tabular CSV: {rec_csv_path} ({len(df_out):,} rows, {len(df_out.columns)} columns)")

    # Save Text Audit Report
    reports_dir = Path("data") / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / "phase14_resolution_recommendation_report.txt"

    report_content = f"""================================================================================
PHASE 14: RESOLUTION RECOMMENDATION ENGINE REPORT
AI-Powered IT Incident Detection & Autonomous Resolution System
================================================================================

1. ENGINE OVERVIEW & PLAYBOOK CATALOG
--------------------------------------------------------------------------------
Playbook Catalog Size        : {len(PLAYBOOK_CATALOG)} domain playbooks
Total Incidents Mapped       : {len(recommendations):,} incident dossiers
Ranking Algorithm            : Multi-Factor Weighted Scoring (RC: 40%, Cat: 25%, KW: 20%, Risk: 15%)

2. QUALITY & SAFETY BENCHMARK RESULTS
--------------------------------------------------------------------------------
Playbook Coverage Rate       : {eval_metrics['Playbook_Coverage_Rate'] * 100:.2f}% (Target: 100.0%)
Average Match Score          : {eval_metrics['Avg_Match_Score'] * 100:.2f}%
Minimum Match Score          : {eval_metrics['Min_Match_Score'] * 100:.2f}%
Safety Policy Compliance     : {eval_metrics['Safety_Policy_Compliance'] * 100:.2f}% (Target: 100.0%)
Safety Violations Detected   : {eval_metrics['Safety_Violations_Detected']}

3. PLAYBOOK & EXECUTION TIER BREAKDOWN
--------------------------------------------------------------------------------
Playbook Distribution:
{json.dumps(eval_metrics['Playbook_Distribution'], indent=2)}

Execution Tier Distribution:
{json.dumps(eval_metrics['Execution_Tier_Distribution'], indent=2)}

Risk Level Distribution:
{json.dumps(eval_metrics['Risk_Level_Distribution'], indent=2)}

4. SAMPLE RESOLUTION RECOMMENDATION (FIRST INCIDENT: INC-SYNTH-0001)
--------------------------------------------------------------------------------
Recommendation ID   : {recommendations[0].recommendation_id}
Incident ID         : {recommendations[0].incident_id}
Block ID            : {recommendations[0].block_id}
Primary Playbook    : {recommendations[0].primary_playbook_id} — {recommendations[0].primary_playbook_name}
Match Score         : {recommendations[0].match_score * 100:.2f}%
Execution Tier      : {recommendations[0].execution_tier} (Automated Eligible: {recommendations[0].automated_execution_eligible})
Risk Level          : {recommendations[0].risk_level}
Action Commands     : {recommendations[0].action_commands}
Rollback Commands   : {recommendations[0].rollback_commands}
Preconditions       : {recommendations[0].safety_preconditions}

5. SYSTEM READINESS FOR PHASE 15 (AUTONOMOUS REMEDIATION)
--------------------------------------------------------------------------------
Every recommendation contains verified CLI commands, parameter substitution,
prerequisites, and rollback procedures ready for execution loops and validation
in Phase 15.
================================================================================
"""
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)
    print(f"  [x] Saved Phase 14 Report: {report_path}")

    print("\n" + "=" * 80)
    print("PHASE 14 RESOLUTION RECOMMENDATION ENGINE COMPLETED SUCCESSFULLY!")
    print("=" * 80)

    return eval_metrics


if __name__ == "__main__":
    run_phase14_pipeline()
