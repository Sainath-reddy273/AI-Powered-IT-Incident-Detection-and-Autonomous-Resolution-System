"""
PHASE 6: REUSABLE FEATURE ENGINEERING HELPER FUNCTIONS
AI-Powered IT Incident Detection & Autonomous Resolution System

Modular, tested, and validated helper functions for transforming parsed HDFS logs
into structured numerical and categorical features.
"""

from pathlib import Path
import re
import numpy as np
import pandas as pd


# ==============================================================================
# GROUP 1: DATASET VALIDATION & COLUMN RESOLUTION
# ==============================================================================
def validate_required_columns(df: pd.DataFrame, required_columns: list[str]) -> None:
    """
    Validate that all required columns exist in the DataFrame.
    Raises ValueError if any required column is missing.
    """
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns in DataFrame: {missing_columns}")


def find_column(df: pd.DataFrame, candidates: list[str], required: bool = True) -> str | None:
    """
    Find the first matching column name from a list of candidate names.
    """
    for candidate in candidates:
        if candidate in df.columns:
            return candidate
    if required:
        raise ValueError(f"None of the candidate columns were found in DataFrame: {candidates}")
    return None


# ==============================================================================
# GROUP 2: TIMESTAMP / TEMPORAL PROCESSING
# ==============================================================================
def convert_timestamp(df: pd.DataFrame, timestamp_col: str) -> pd.DataFrame:
    """
    Convert a timestamp column to pandas datetime and sort chronologically.
    Returns a clean copy.
    """
    result = df.copy()
    result[timestamp_col] = pd.to_datetime(result[timestamp_col], errors="coerce")
    # Chronological sort is mandatory for valid time-series windows
    result = result.sort_values(timestamp_col).reset_index(drop=True)
    return result


def create_temporal_features(df: pd.DataFrame, timestamp_col: str) -> pd.DataFrame:
    """
    Create calendar, clock, and arrival delta features from a timestamp column.
    """
    result = df.copy()
    ts = result[timestamp_col]

    result["hour"] = ts.dt.hour
    result["minute"] = ts.dt.minute
    result["second"] = ts.dt.second
    result["day_of_week"] = ts.dt.dayofweek
    result["day"] = ts.dt.day
    result["month"] = ts.dt.month
    result["is_weekend"] = (ts.dt.dayofweek >= 5).astype("int8")

    # Time delta between consecutive logs in seconds (burst detector)
    result["time_delta_sec"] = ts.diff().dt.total_seconds().fillna(0).astype("float64")
    return result


# ==============================================================================
# GROUP 3: LOG-LEVEL PROCESSING
# ==============================================================================
def normalize_log_level(series: pd.Series) -> pd.Series:
    """
    Normalize log-level values for consistent case-insensitive matching.
    """
    return series.astype("string").str.strip().str.upper()


def create_log_level_features(df: pd.DataFrame, level_col: str) -> pd.DataFrame:
    """
    Create binary indicators for common log levels.
    """
    result = df.copy()
    levels = normalize_log_level(result[level_col])

    result["is_error"] = levels.eq("ERROR").astype("int8")
    result["is_warning"] = levels.isin(["WARN", "WARNING"]).astype("int8")
    result["is_info"] = levels.eq("INFO").astype("int8")
    return result


# ==============================================================================
# GROUP 4: MESSAGE TEXT INDICATORS
# ==============================================================================
def create_message_indicators(df: pd.DataFrame, message_col: str) -> pd.DataFrame:
    """
    Extract explainable domain regex indicators from log messages.
    """
    result = df.copy()
    msg = result[message_col].fillna("").astype("string").str.lower()

    result["contains_error_keyword"] = (
        msg.str.contains(r"error|exception|failed|failure", regex=True, na=False)
    ).astype("int8")

    result["contains_timeout"] = (
        msg.str.contains(r"timeout|timed\s*out", regex=True, na=False)
    ).astype("int8")

    result["contains_block_id"] = (
        msg.str.contains(r"blk[_\-]?\d+", regex=True, na=False)
    ).astype("int8")

    result["contains_ip"] = (
        msg.str.contains(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", regex=True, na=False)
    ).astype("int8")

    result["extracted_size_mb"] = (
        msg.str.extract(r"size\s+(\d+)").astype("float64").fillna(0.0) / (1024 * 1024)
    ).values.flatten()

    return result


# ==============================================================================
# GROUP 5: TEMPLATE & CATEGORICAL FREQUENCY ENCODINGS
# ==============================================================================
def add_template_frequency(
    df: pd.DataFrame, template_col: str, output_col: str = "template_frequency"
) -> pd.DataFrame:
    """
    Add absolute frequency and information rarity score for each log template.
    """
    result = df.copy()
    freqs = result[template_col].value_counts(dropna=False)
    total_count = len(result)

    # 1. Frequency
    result[output_col] = result[template_col].map(freqs)

    # 2. Information Rarity Score: -log10(P(template))
    probs = freqs / total_count
    rarity_map = -np.log10(probs)
    result["template_rarity_score"] = result[template_col].map(rarity_map).astype("float64")

    # 3. High-risk template indicators
    result["is_exception_template"] = (result[template_col] == "E9").astype("int8")
    result["is_recovery_template"] = (result[template_col].isin(["E12", "E13", "E14"])).astype("int8")

    return result


def add_frequency_feature(
    df: pd.DataFrame, source_col: str, output_col: str
) -> pd.DataFrame:
    """
    Add frequency count for any categorical column.
    """
    result = df.copy()
    frequencies = result[source_col].value_counts(dropna=False)
    result[output_col] = result[source_col].map(frequencies)
    return result


# ==============================================================================
# GROUP 6: TIME-WINDOW & ROLLING WARNING RATE FEATURES (No Future Leakage)
# ==============================================================================
def add_time_window_counts(
    df: pd.DataFrame,
    timestamp_col: str,
    windows: tuple[str, ...] = ("1min", "5min", "10min")
) -> pd.DataFrame:
    """
    Calculates retrospective rolling log counts over time windows.
    Strictly retrospective: closed='both' looking backward (t <= T_current).
    """
    result = df.copy()
    result = result.sort_values(timestamp_col).reset_index(drop=True)

    indexed = result.set_index(timestamp_col)

    for window in windows:
        window_suffix = window.replace("min", "m")
        col_name = f"log_count_{window_suffix}"
        indexed[col_name] = indexed.rolling(window, closed="both")["LineId"].count().values

    return indexed.reset_index()


def add_log_level_rates(
    df: pd.DataFrame,
    timestamp_col: str,
    window: str = "5min"
) -> pd.DataFrame:
    """
    Calculates historical rolling warning rates over a retrospective time window.
    Rate = (Warnings in trailing window) / (Total Logs in trailing window).
    """
    result = df.copy()
    result = result.sort_values(timestamp_col).reset_index(drop=True)

    indexed = result.set_index(timestamp_col)
    rolling_window = indexed.rolling(window, closed="both")

    rolling_total = rolling_window["LineId"].count().values
    rolling_warn = rolling_window["is_warning"].sum().values
    rolling_error = rolling_window["is_error"].sum().values

    # Safe division avoiding divide-by-zero
    warn_rate = np.where(rolling_total > 0, rolling_warn / rolling_total, 0.0)
    error_rate = np.where(rolling_total > 0, rolling_error / rolling_total, 0.0)

    result[f"rolling_warn_count_{window.replace('min', 'm')}"] = rolling_warn.astype("int32")
    result[f"rolling_error_count_{window.replace('min', 'm')}"] = rolling_error.astype("int32")
    result[f"rolling_warn_rate_{window.replace('min', 'm')}"] = warn_rate.astype("float64")
    result[f"rolling_error_rate_{window.replace('min', 'm')}"] = error_rate.astype("float64")

    return result


# ==============================================================================
# GROUP 7: COMPONENT ONE-HOT INDICATORS
# ==============================================================================
def create_component_features(df: pd.DataFrame, component_col: str) -> pd.DataFrame:
    """
    Create frequency and one-hot binary indicators for major HDFS subsystems.
    """
    result = df.copy()
    comp_series = result[component_col].fillna("").astype("string")

    result["comp_fsnamesystem"] = comp_series.str.contains("FSNamesystem").astype("int8")
    result["comp_packetresponder"] = comp_series.str.contains("PacketResponder").astype("int8")
    result["comp_blockreceiver"] = comp_series.str.contains("BlockReceiver").astype("int8")
    result["comp_dataxceiver"] = comp_series.str.contains("DataXceiver").astype("int8")

    return add_frequency_feature(result, component_col, "component_frequency")


# ==============================================================================
# GROUP 8: FEATURE INSPECTION & VALIDATION QUALITY GATES
# ==============================================================================
def get_numeric_features(df: pd.DataFrame, exclude: list[str] | None = None) -> list[str]:
    """
    Return all numerical column names in DataFrame excluding explicitly excluded columns.
    """
    exclude_set = set(exclude or [])
    return [
        col for col in df.select_dtypes(include=np.number).columns
        if col not in exclude_set
    ]


def check_missing_and_infinite(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return a summary of missing (NaN) and infinite (inf/-inf) values per column.
    """
    numeric_df = df.select_dtypes(include=np.number)
    infinite_counts = pd.Series(
        np.isinf(numeric_df).sum(),
        index=numeric_df.columns
    )

    summary = pd.DataFrame({
        "missing_count": df.isna().sum(),
        "infinite_count": infinite_counts.reindex(df.columns, fill_value=0)
    })
    return summary


def validate_feature_dataframe(df: pd.DataFrame, target_col: str | None = None) -> None:
    """
    Full quality gate validation before saving or modeling.
    """
    numeric_df = df.select_dtypes(include=np.number)
    num_nan_count = numeric_df.isna().sum().sum()
    inf_count = np.isinf(numeric_df).sum().sum()

    print("=" * 70)
    print("FEATURE DATAFRAME QUALITY REPORT")
    print("=" * 70)
    print(f"Total Rows:     {df.shape[0]:,}")
    print(f"Total Columns:  {df.shape[1]}")
    print(f"Numeric NaNs:   {num_nan_count}")
    print(f"Infinite values:{inf_count}")

    assert num_nan_count == 0, f"Quality Gate Failed: Found {num_nan_count} NaNs in numeric features!"
    assert inf_count == 0, f"Quality Gate Failed: Found {inf_count} Infinite values!"

    if target_col and target_col in df.columns:
        print(f"\nTarget ({target_col}) Distribution:")
        print(df[target_col].value_counts(dropna=False))

    print("\n [x] All Quality Gate Assertions Passed Successfully!")
