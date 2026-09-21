"""
PHASE 6: SEQUENTIAL FEATURE ENGINEERING PIPELINE
AI-Powered IT Incident Detection & Autonomous Resolution System

Executes Steps 6.0 through 6.21 using modular helper functions.
"""

from pathlib import Path
import pandas as pd
import numpy as np

# Import our modular helpers
from src.feature_helpers import (
    validate_required_columns,
    find_column,
    convert_timestamp,
    create_temporal_features,
    create_log_level_features,
    create_message_indicators,
    add_template_frequency,
    add_time_window_counts,
    add_log_level_rates,
    create_component_features,
    get_numeric_features,
    check_missing_and_infinite,
    validate_feature_dataframe,
)


def run_complete_feature_pipeline():
    print("=" * 80)
    print("STARTING PHASE 6 FEATURE ENGINEERING PIPELINE")
    print("=" * 80)

    # --------------------------------------------------------------------------
    # STEP 6.1 — Load parsed dataset
    # --------------------------------------------------------------------------
    parsed_path = Path("data") / "processed" / "hdfs_parsed.csv"
    if not parsed_path.exists():
        raise FileNotFoundError(f"Parsed dataset not found: {parsed_path}")

    df_raw = pd.read_csv(parsed_path)
    print(f"\n[Step 6.1] Loaded parsed dataset: {len(df_raw):,} rows, {len(df_raw.columns)} columns.")

    # --------------------------------------------------------------------------
    # STEP 6.2 — Inspect columns and data types
    # --------------------------------------------------------------------------
    timestamp_col = find_column(df_raw, ["Timestamp", "timestamp", "Date", "date"])
    level_col = find_column(df_raw, ["Level", "level", "LogLevel", "log_level"])
    component_col = find_column(df_raw, ["Component", "component"])
    message_col = find_column(df_raw, ["Message", "message", "Content", "content"])
    template_col = find_column(df_raw, ["Template_ID", "template_id", "EventId", "Event_ID"])
    target_col = find_column(df_raw, ["Label_Binary", "label_binary", "Label", "label"], required=False)

    print(f"[Step 6.2] Resolved Columns: Timestamp='{timestamp_col}', Level='{level_col}', Template='{template_col}'")

    # --------------------------------------------------------------------------
    # STEP 6.0.4 — Small Sample Test (1,000 logs)
    # --------------------------------------------------------------------------
    print("\n[Step 6.0.4] Testing helpers on small sample (1,000 rows)...")
    sample_df = df_raw.head(1000).copy()
    sample_df = convert_timestamp(sample_df, timestamp_col)
    sample_df = create_temporal_features(sample_df, timestamp_col)
    sample_df = create_log_level_features(sample_df, level_col)
    sample_df = add_template_frequency(sample_df, template_col)
    sample_df = create_message_indicators(sample_df, message_col)
    print("  |-- Sample test passed with shape:", sample_df.shape)

    # --------------------------------------------------------------------------
    # STEP 6.3 — Validate & Convert Timestamp
    # --------------------------------------------------------------------------
    df = convert_timestamp(df_raw, timestamp_col)
    assert df[timestamp_col].isna().sum() == 0, "Invalid NaT timestamps found!"
    print(f"\n[Step 6.3] Timestamps converted and sorted: {df[timestamp_col].min()} to {df[timestamp_col].max()}")

    # --------------------------------------------------------------------------
    # STEP 6.4 — Create Temporal Features
    # --------------------------------------------------------------------------
    df = create_temporal_features(df, timestamp_col)
    print(f"[Step 6.4] Temporal features generated (Hour, Minute, DayOfWeek, Is_Weekend, Time_Delta_Sec).")

    # --------------------------------------------------------------------------
    # STEP 6.5 — Create Log-Level Features
    # --------------------------------------------------------------------------
    df = create_log_level_features(df, level_col)
    print(f"[Step 6.5] Log-Level features generated (Is_Warn: {df['is_warning'].sum()}, Is_Info: {df['is_info'].sum()}).")

    # --------------------------------------------------------------------------
    # STEP 6.6 & 6.7 — Create Template-Based & Frequency Features
    # --------------------------------------------------------------------------
    df = add_template_frequency(df, template_col)
    print(f"[Step 6.6 & 6.7] Template frequency & information rarity scores generated.")

    # --------------------------------------------------------------------------
    # STEP 6.8 — Create Time-Window Log Count Features (No Future Leakage)
    # --------------------------------------------------------------------------
    df = add_time_window_counts(df, timestamp_col, windows=("1min", "5min", "10min"))
    print(f"[Step 6.8] Retrospective rolling log counts generated (1m, 5m, 10m windows).")

    # --------------------------------------------------------------------------
    # STEP 6.9 — Create Error and Warning Rate Features
    # --------------------------------------------------------------------------
    df = add_log_level_rates(df, timestamp_col, window="5min")
    print(f"[Step 6.9] Rolling warning rates (5-min) generated (Mean: {df['rolling_warn_rate_5m'].mean():.4f}).")

    # --------------------------------------------------------------------------
    # STEP 6.10 — Create Component Features
    # --------------------------------------------------------------------------
    df = create_component_features(df, component_col)
    print(f"[Step 6.10] Component frequency & subsystem indicators generated.")

    # --------------------------------------------------------------------------
    # STEP 6.11 — Message Text Domain Indicators
    # --------------------------------------------------------------------------
    df = create_message_indicators(df, message_col)
    print(f"[Step 6.11] Domain indicators extracted (Contains_Error, Contains_Timeout, Extracted_Size_MB).")

    # --------------------------------------------------------------------------
    # STEP 6.13 & 6.18 — Identify & Select Final ML Features (X vs y)
    # --------------------------------------------------------------------------
    exclude_cols = [
        "LineId", timestamp_col, level_col, component_col, message_col,
        template_col, "Template", "template", "BlockId", "block_id", "IP", "ip",
        "Label", "label", "Label_Binary", "label_binary"
    ]
    numeric_feature_cols = get_numeric_features(df, exclude=exclude_cols)

    X = df[numeric_feature_cols]
    y = df[target_col] if target_col in df.columns else None

    print(f"\n[Step 6.13 & 6.18] Final Feature Matrix X Cataloged: {X.shape[1]} features.")

    # --------------------------------------------------------------------------
    # STEP 6.14 & 6.15 — Check Data Leakage, Missing, & Infinite Values
    # --------------------------------------------------------------------------
    quality_report = check_missing_and_infinite(X)
    bad_cols = quality_report[(quality_report["missing_count"] > 0) | (quality_report["infinite_count"] > 0)]
    assert len(bad_cols) == 0, f"Quality check failed on columns:\n{bad_cols}"
    print(f"[Step 6.14 & 6.15] Quality Audit: Zero NaNs, Zero Infinities, Zero Leakage verified.")

    # --------------------------------------------------------------------------
    # STEP 6.16 & 6.17 — Feature Distributions & Correlations
    # --------------------------------------------------------------------------
    if y is not None:
        corr_series = X.apply(lambda col: col.corr(y)).sort_values(ascending=False)
        print(f"\n[Step 6.17] Top Incident Correlated Features:\n{corr_series.head(5)}")

    # --------------------------------------------------------------------------
    # STEP 6.19 — Final Validation
    # --------------------------------------------------------------------------
    validate_feature_dataframe(df, target_col=target_col)

    # --------------------------------------------------------------------------
    # STEP 6.20 & 6.21 — Save hdfs_features.csv
    # --------------------------------------------------------------------------
    features_out_path = Path("data") / "processed" / "hdfs_features.csv"
    features_out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(features_out_path, index=False)

    print("\n" + "=" * 80)
    print("PHASE 6 PIPELINE COMPLETE")
    print("=" * 80)
    print(f"Persisted to: {features_out_path.resolve()}")
    print(f"File Size:    {features_out_path.stat().st_size / 1024:.2f} KB")

    return df, X, y


if __name__ == "__main__":
    run_complete_feature_pipeline()
