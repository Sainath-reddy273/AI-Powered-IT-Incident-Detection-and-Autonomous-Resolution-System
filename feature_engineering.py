"""
PHASE 6: FEATURE ENGINEERING MODULE
AI-Powered IT Incident Detection & Autonomous Resolution System

Transforms parsed HDFS logs into rich numerical, categorical, temporal,
and frequency-based feature vectors for Machine Learning Anomaly Detection.
"""

from pathlib import Path
import re
import numpy as np
import pandas as pd


# ==============================================================================
# 1. LOAD PARSED DATASET
# ==============================================================================
def load_parsed_data(parsed_path: Path) -> pd.DataFrame:
    """Loads Phase 5 parsed dataset with validation."""
    if not parsed_path.exists():
        raise FileNotFoundError(f"Parsed file not found at: {parsed_path}")

    df = pd.read_csv(parsed_path)
    # Ensure Timestamp is parsed as datetime
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")

    # Sort chronologically to ensure valid time-series feature calculation
    df = df.sort_values("Timestamp").reset_index(drop=True)
    return df


# ==============================================================================
# 2. FEATURE GENERATION ENGINE
# ==============================================================================
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes temporal, log-level, template, rolling window, component,
    and message-based features without data leakage.
    """
    feat_df = df.copy()

    print("\n" + "=" * 70)
    print("ENGINEERING FEATURES")
    print("=" * 70)

    # --------------------------------------------------------------------------
    # A. TEMPORAL FEATURES
    # --------------------------------------------------------------------------
    feat_df["Hour"] = feat_df["Timestamp"].dt.hour
    feat_df["Minute"] = feat_df["Timestamp"].dt.minute
    feat_df["Second"] = feat_df["Timestamp"].dt.second
    feat_df["DayOfWeek"] = feat_df["Timestamp"].dt.dayofweek
    feat_df["Is_Weekend"] = (feat_df["DayOfWeek"] >= 5).astype(int)

    # Inter-log arrival time delta (in seconds)
    time_diff = feat_df["Timestamp"].diff().dt.total_seconds().fillna(0)
    feat_df["Time_Delta_Sec"] = time_diff

    print(" [x] Created Temporal Features: Hour, Minute, Second, DayOfWeek, Is_Weekend, Time_Delta_Sec")

    # --------------------------------------------------------------------------
    # B. LOG-LEVEL BINARY FEATURES
    # --------------------------------------------------------------------------
    feat_df["Is_Warn"] = (feat_df["Level"] == "WARN").astype(int)
    feat_df["Is_Info"] = (feat_df["Level"] == "INFO").astype(int)
    feat_df["Is_Error"] = (feat_df["Level"] == "ERROR").astype(int)

    print(" [x] Created Log-Level Features: Is_Warn, Is_Info, Is_Error")

    # --------------------------------------------------------------------------
    # C. TEMPLATE FREQUENCY & RARITY FEATURES
    # --------------------------------------------------------------------------
    total_logs = len(feat_df)
    template_counts = feat_df["Template_ID"].value_counts()

    # Absolute frequency of the template
    feat_df["Template_Frequency"] = feat_df["Template_ID"].map(template_counts)

    # Information-theoretic rarity score: -log10(P(Template))
    # Rarer templates produce higher rarity scores
    template_probs = template_counts / total_logs
    rarity_map = -np.log10(template_probs)
    feat_df["Template_Rarity_Score"] = feat_df["Template_ID"].map(rarity_map)

    # Specific High-Risk Incident Template Flags
    feat_df["Is_Exception_Template"] = (feat_df["Template_ID"] == "E9").astype(int)
    feat_df["Is_Replication_Recovery_Template"] = feat_df["Template_ID"].isin(["E12", "E13", "E14"]).astype(int)

    print(" [x] Created Template Features: Template_Frequency, Template_Rarity_Score, Is_Exception_Template, Is_Replication_Recovery_Template")

    # --------------------------------------------------------------------------
    # D. ROLLING TIME-WINDOW FEATURES (Strictly Retrospective - No Future Leakage)
    # --------------------------------------------------------------------------
    # Set temporal index for rolling window computation
    temp_series = feat_df.set_index("Timestamp")

    # 5-minute rolling window calculations
    rolling_5min = temp_series.rolling("5min", closed="both")
    feat_df["Rolling_Log_Count_5min"] = rolling_5min["LineId"].count().values
    feat_df["Rolling_Warn_Count_5min"] = rolling_5min["Is_Warn"].sum().values

    # Warning rate in the last 5 minutes (handles division by zero safely)
    feat_df["Rolling_Warn_Rate_5min"] = np.where(
        feat_df["Rolling_Log_Count_5min"] > 0,
        feat_df["Rolling_Warn_Count_5min"] / feat_df["Rolling_Log_Count_5min"],
        0.0
    )

    print(" [x] Created Rolling Window Features (5-min): Rolling_Log_Count_5min, Rolling_Warn_Count_5min, Rolling_Warn_Rate_5min")

    # --------------------------------------------------------------------------
    # E. COMPONENT-BASED ENCODING
    # --------------------------------------------------------------------------
    comp_counts = feat_df["Component"].value_counts()
    feat_df["Component_Frequency"] = feat_df["Component"].map(comp_counts)

    feat_df["Component_FSNamesystem"] = feat_df["Component"].str.contains("FSNamesystem").astype(int)
    feat_df["Component_PacketResponder"] = feat_df["Component"].str.contains("PacketResponder").astype(int)
    feat_df["Component_BlockReceiver"] = feat_df["Component"].str.contains("BlockReceiver").astype(int)
    feat_df["Component_DataXceiver"] = feat_df["Component"].str.contains("DataXceiver").astype(int)

    print(" [x] Created Component Features: Component_Frequency, FSNamesystem/PacketResponder/BlockReceiver/DataXceiver flags")

    # --------------------------------------------------------------------------
    # F. MESSAGE DOMAIN INDICATORS & NUMERICAL METRICS
    # --------------------------------------------------------------------------
    feat_df["Has_Exception"] = feat_df["Message"].str.contains(r"exception|error|failed", case=False).astype(int)
    feat_df["Has_Timeout"] = feat_df["Message"].str.contains(r"timeout|timed\s*out", case=False).astype(int)
    feat_df["Has_Size"] = feat_df["Message"].str.contains(r"\bsize\b", case=False).astype(int)
    feat_df["Extracted_BlockSize_MB"] = (
        feat_df["Message"].str.extract(r"size\s+(\d+)").astype(float).fillna(0) / (1024 * 1024)
    )

    print(" [x] Created Domain Message Indicators: Has_Exception, Has_Timeout, Has_Size, Extracted_BlockSize_MB")

    return feat_df


# ==============================================================================
# 3. VALIDATION & DATA LEAKAGE CHECKS
# ==============================================================================
def validate_feature_matrix(df: pd.DataFrame, feature_cols: list[str]) -> None:
    """Performs validation assertions against NaNs, infinities, and leakage."""
    print("\n" + "=" * 70)
    print("FEATURE MATRIX VALIDATION")
    print("=" * 70)

    X = df[feature_cols]

    # Check 1: No missing / NaN values in feature set
    nan_count = X.isnull().sum().sum()
    assert nan_count == 0, f"Validation Failed: Found {nan_count} NaN values in feature matrix!"
    print(f" [x] Check 1 Passed: Zero NaNs across all {len(feature_cols)} feature columns.")

    # Check 2: No infinite values
    inf_count = np.isinf(X.select_dtypes(include=[np.number])).sum().sum()
    assert inf_count == 0, f"Validation Failed: Found {inf_count} infinite values!"
    print(f" [x] Check 2 Passed: Zero infinite values.")

    # Check 3: Target Separation (No target leakage in X)
    assert "Label" not in feature_cols and "Label_Binary" not in feature_cols, (
        "CRITICAL LEAKAGE: Target label found inside feature matrix X!"
    )
    print(" [x] Check 3 Passed: Target labels strictly excluded from feature matrix X.")

    # Check 4: Data types consistency
    non_numeric = X.select_dtypes(exclude=[np.number, bool]).columns.tolist()
    assert len(non_numeric) == 0, f"Non-numeric columns in ML matrix: {non_numeric}"
    print(f" [x] Check 4 Passed: 100% of ML features are numerical/binary floats or ints.")


# ==============================================================================
# 4. MAIN PIPELINE EXECUTION
# ==============================================================================
def run_feature_pipeline():
    parsed_csv_path = Path("data") / "processed" / "hdfs_parsed.csv"
    features_csv_path = Path("data") / "processed" / "hdfs_features.csv"

    # 1. Load data
    df_parsed = load_parsed_data(parsed_csv_path)

    # 2. Engineer features
    df_features = engineer_features(df_parsed)

    # 3. Define the official numerical feature list for ML (X)
    feature_columns = [
        # Temporal
        "Hour",
        "Minute",
        "Second",
        "DayOfWeek",
        "Is_Weekend",
        "Time_Delta_Sec",
        # Log Level
        "Is_Warn",
        "Is_Info",
        "Is_Error",
        # Template & Rarity
        "Template_Frequency",
        "Template_Rarity_Score",
        "Is_Exception_Template",
        "Is_Replication_Recovery_Template",
        # Rolling Window Rates
        "Rolling_Log_Count_5min",
        "Rolling_Warn_Count_5min",
        "Rolling_Warn_Rate_5min",
        # Component
        "Component_Frequency",
        "Component_FSNamesystem",
        "Component_PacketResponder",
        "Component_BlockReceiver",
        "Component_DataXceiver",
        # Message Indicators & Size
        "Has_Exception",
        "Has_Timeout",
        "Has_Size",
        "Extracted_BlockSize_MB",
    ]

    # 4. Validate
    validate_feature_matrix(df_features, feature_columns)

    # 5. Save final feature dataset
    features_csv_path.parent.mkdir(parents=True, exist_ok=True)
    df_features.to_csv(features_csv_path, index=False)

    print("\n" + "=" * 70)
    print("FEATURE ENGINEERING COMPLETE & PERSISTED")
    print("=" * 70)
    print(f" Dataset Shape:   {df_features.shape[0]} rows, {df_features.shape[1]} columns")
    print(f" ML Feature Count: {len(feature_columns)} numerical features in X")
    print(f" Target Label (y): 'Label_Binary' (Normal: 0, Anomaly: 1)")
    print(f" Saved Output to:  {features_csv_path.resolve()}")
    print(f" File Size:        {features_csv_path.stat().st_size / 1024:.2f} KB")

    return df_features, feature_columns


if __name__ == "__main__":
    run_feature_pipeline()
