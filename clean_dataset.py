"""
HDFS Log Data Cleaning and Preprocessing Pipeline
Following 9-Step Pipeline:
1. Load data
2. Inspect data
3. Remove duplicates
4. Handle missing values
5. Clean unnecessary characters
6. Standardize timestamps
7. Separate log fields
8. Handle labels
9. Validate cleaned data
-> Clean Dataset
"""

import os
import re
import kagglehub
import pandas as pd


def step1_load_data():
    """Step 1: Load raw structured logs and ground-truth anomaly labels."""
    print("\n" + "=" * 70)
    print("STEP 1: LOADING RAW DATA")
    print("=" * 70)

    dataset_path = kagglehub.dataset_download(
        "ayenuryrr/loghub-hdfs-hadoop-distributed-file-system-data"
    )
    log_csv = os.path.join(dataset_path, "HDFS_2k", "HDFS_2k.log_structured.csv")
    label_csv = os.path.join(
        dataset_path, "HDFS_v1", "preprocessed", "anomaly_label.csv"
    )

    print(f"Log source path:   {log_csv}")
    print(f"Label source path: {label_csv}")

    df_logs = pd.read_csv(log_csv)
    df_labels = pd.read_csv(label_csv)

    print(f"Loaded Logs Shape:   {df_logs.shape[0]} rows, {df_logs.shape[1]} columns")
    print(f"Loaded Labels Shape: {df_labels.shape[0]} rows, {df_labels.shape[1]} columns")
    return df_logs, df_labels


def step2_inspect_data(df: pd.DataFrame):
    """Step 2: Inspect schema, datatypes, and initial stats."""
    print("\n" + "=" * 70)
    print("STEP 2: INSPECTING DATA")
    print("=" * 70)
    print(f"Columns ({len(df.columns)}): {list(df.columns)}")
    print("\nData Types:")
    print(df.dtypes)
    print("\nMissing values per column:")
    print(df.isnull().sum())
    print("\nUnique Log Levels:", df["Level"].unique().tolist())
    print("Unique Components Count:", df["Component"].nunique())
    print("Unique Event IDs Count:", df["EventId"].nunique())
    return df


def step3_remove_duplicates(df: pd.DataFrame):
    """Step 3: Identify and remove duplicate log entries."""
    print("\n" + "=" * 70)
    print("STEP 3: REMOVING DUPLICATES")
    print("=" * 70)
    initial_count = len(df)
    # Check duplicates ignoring LineId
    subset_cols = [c for c in df.columns if c != "LineId"]
    duplicate_count = df.duplicated(subset=subset_cols).sum()

    print(f"Duplicate rows found (excluding LineId): {duplicate_count}")
    df_clean = df.drop_duplicates(subset=subset_cols, keep="first").reset_index(drop=True)
    print(f"Rows before: {initial_count} -> Rows after: {len(df_clean)}")
    return df_clean


def step4_handle_missing_values(df: pd.DataFrame):
    """Step 4: Detect and handle missing or corrupted values."""
    print("\n" + "=" * 70)
    print("STEP 4: HANDLING MISSING VALUES")
    print("=" * 70)
    missing_counts = df.isnull().sum()
    print("Missing count per column before treatment:")
    print(missing_counts[missing_counts > 0] if (missing_counts > 0).any() else "No missing values found!")

    # Impute or fill string fallbacks if any nulls exist
    df["Level"] = df["Level"].fillna("UNKNOWN")
    df["Component"] = df["Component"].fillna("UnknownComponent")
    df["Content"] = df["Content"].fillna("")
    df["EventTemplate"] = df["EventTemplate"].fillna("")

    return df


def step5_clean_characters(df: pd.DataFrame):
    """Step 5: Clean unnecessary whitespaces, special characters, and formatting anomalies."""
    print("\n" + "=" * 70)
    print("STEP 5: CLEANING UNNECESSARY CHARACTERS")
    print("=" * 70)
    string_cols = ["Level", "Component", "Content", "EventId", "EventTemplate"]

    for col in string_cols:
        if col in df.columns:
            # Strip outer whitespace
            df[col] = df[col].astype(str).str.strip()
            # Replace multiple whitespace/tabs with single space
            df[col] = df[col].str.replace(r"\s+", " ", regex=True)

    print("String columns trimmed and normalized.")
    return df


def step6_standardize_timestamps(df: pd.DataFrame):
    """
    Step 6: Standardize raw Date (YYMMDD) and Time (HHMMSS) into ISO-8601 Datetime.
    Example: Date=81109, Time=203615 -> '2008-11-09 20:36:15'
    """
    print("\n" + "=" * 70)
    print("STEP 6: STANDARDIZING TIMESTAMPS")
    print("=" * 70)

    # Pad Date to 6 digits (e.g. 81109 -> 081109)
    date_str = df["Date"].astype(str).str.zfill(6)
    # Pad Time to 6 digits (e.g. 93012 -> 093012)
    time_str = df["Time"].astype(str).str.zfill(6)

    datetime_str = "20" + date_str + time_str  # YYYYMMDDHHMMSS
    df["Timestamp"] = pd.to_datetime(datetime_str, format="%Y%m%d%H%M%S", errors="coerce")

    print(f"Timestamp parsed. Range: {df['Timestamp'].min()} to {df['Timestamp'].max()}")
    print("Sample converted timestamps:")
    print(df[["Date", "Time", "Timestamp"]].head(3))
    return df


def step7_separate_log_fields(df: pd.DataFrame):
    r"""
    Step 7: Separate and extract key domain entities from log Content.
    - BlockId: blk_-?\d+
    - IP_Address: \d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}
    - Size_Bytes: extracted if log reports size
    """
    print("\n" + "=" * 70)
    print("STEP 7: SEPARATING LOG FIELDS")
    print("=" * 70)

    # Extract Block ID
    df["BlockId"] = df["Content"].str.extract(r"(blk_-?\d+)", expand=False)

    # Extract IP address if present
    df["IP_Address"] = df["Content"].str.extract(
        r"(\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b)", expand=False
    )

    # Extract Block Size in Bytes if present (e.g. "size 67108864")
    df["BlockSize_Bytes"] = df["Content"].str.extract(r"size\s+(\d+)", expand=False).astype(float)

    # Clean component name (remove dfs. package prefix for readable sub-module)
    df["Subsystem"] = df["Component"].str.replace(r"^dfs\.", "", regex=True)

    print(f"Extracted 'BlockId' (Found in {df['BlockId'].notnull().sum()}/{len(df)} logs)")
    print(f"Extracted 'IP_Address' (Found in {df['IP_Address'].notnull().sum()}/{len(df)} logs)")
    print(f"Extracted 'BlockSize_Bytes' (Found in {df['BlockSize_Bytes'].notnull().sum()}/{len(df)} logs)")

    return df


def step8_handle_labels(df_logs: pd.DataFrame, df_labels: pd.DataFrame):
    """
    Step 8: Join log blocks with ground-truth anomaly labels and encode binary targets.
    """
    print("\n" + "=" * 70)
    print("STEP 8: HANDLING LABELS (ANOMALY GROUND TRUTH)")
    print("=" * 70)

    # Merge on BlockId
    df_merged = df_logs.merge(df_labels, on="BlockId", how="left")

    # If some block IDs are not in label set, fill with 'Unknown'
    df_merged["Label"] = df_merged["Label"].fillna("Unknown")

    # Binary label: 1 = Anomaly, 0 = Normal, -1 = Unknown
    label_map = {"Normal": 0, "Anomaly": 1, "Unknown": -1}
    df_merged["Label_Binary"] = df_merged["Label"].map(label_map)

    print("Label distribution across log entries:")
    print(df_merged["Label"].value_counts(dropna=False))
    return df_merged


def step9_validate_cleaned_data(df: pd.DataFrame, output_path: str = "cleaned_hdfs_logs.csv"):
    """
    Step 9: Validate data integrity and save the final clean dataset.
    """
    print("\n" + "=" * 70)
    print("STEP 9: VALIDATING AND EXPORTING CLEAN DATASET")
    print("=" * 70)

    # Assertions / Quality checks
    assert len(df) > 0, "Cleaned dataframe is empty!"
    assert "Timestamp" in df.columns, "Timestamp column is missing!"
    assert "BlockId" in df.columns, "BlockId column is missing!"
    assert "Label_Binary" in df.columns, "Label_Binary is missing!"

    print("Quality Checks Passed:")
    print(f"  [x] Total Clean Rows:       {len(df):,}")
    print(f"  [x] Total Columns:          {len(df.columns)}")
    print(f"  [x] Null Timestamps:        {df['Timestamp'].isnull().sum()}")
    print(f"  [x] Unique Blocks Captured: {df['BlockId'].nunique():,}")

    # Reorder columns logically
    ordered_cols = [
        "LineId",
        "Timestamp",
        "Level",
        "Subsystem",
        "Component",
        "EventId",
        "BlockId",
        "IP_Address",
        "BlockSize_Bytes",
        "Label",
        "Label_Binary",
        "EventTemplate",
        "Content",
    ]
    # Filter to only existing columns
    ordered_cols = [c for c in ordered_cols if c in df.columns]
    df_final = df[ordered_cols]

    # Save to CSV
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    df_final.to_csv(output_path, index=False)
    print(f"\n Clean Dataset exported to: {os.path.abspath(output_path)}")
    print(f"File size: {os.path.getsize(output_path) / 1024:.2f} KB")

    print("\n--- Final Clean Dataset Sample ---")
    print(df_final[["Timestamp", "Level", "Subsystem", "EventId", "BlockId", "Label"]].head(5))

    return df_final


def run_pipeline():
    """Main function executing all 9 steps in sequence."""
    print("=" * 70)
    print(" STARTING HDFS LOG CLEANING & PREPROCESSING PIPELINE")
    print("=" * 70)

    # 1. Load data
    df_logs, df_labels = step1_load_data()

    # 2. Inspect data
    df_logs = step2_inspect_data(df_logs)

    # 3. Remove duplicates
    df_logs = step3_remove_duplicates(df_logs)

    # 4. Handle missing values
    df_logs = step4_handle_missing_values(df_logs)

    # 5. Clean unnecessary characters
    df_logs = step5_clean_characters(df_logs)

    # 6. Standardize timestamps
    df_logs = step6_standardize_timestamps(df_logs)

    # 7. Separate log fields
    df_logs = step7_separate_log_fields(df_logs)

    # 8. Handle labels
    df_logs = step8_handle_labels(df_logs, df_labels)

    # 9. Validate cleaned data
    df_clean = step9_validate_cleaned_data(df_logs, output_path="cleaned_hdfs_logs.csv")

    print("\n" + "=" * 70)
    print(" PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    return df_clean


if __name__ == "__main__":
    run_pipeline()
