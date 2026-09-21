"""
PHASE 5: LOG PARSING MODULE
AI-Powered IT Incident Detection & Autonomous Resolution System

This script parses raw unstructured HDFS logs into structured, normalized
log events with generalized templates and unique Template IDs.
"""

import os
import re
import shutil
import kagglehub
import pandas as pd


# ==============================================================================
# 1. SETUP PROJECT DIRECTORY STRUCTURE
# ==============================================================================
def setup_directories():
    """Creates the standard project directory layout."""
    raw_dir = os.path.join("data", "raw", "HDFS")
    processed_dir = os.path.join("data", "processed")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)

    # Download or get from Kaggle cache
    kaggle_path = kagglehub.dataset_download(
        "ayenuryrr/loghub-hdfs-hadoop-distributed-file-system-data"
    )
    src_raw_log = os.path.join(kaggle_path, "HDFS_2k", "HDFS_2k.log")
    src_labels = os.path.join(kaggle_path, "HDFS_v1", "preprocessed", "anomaly_label.csv")

    dest_raw_log = os.path.join(raw_dir, "HDFS_2k.log")
    dest_labels = os.path.join(raw_dir, "anomaly_label.csv")

    if not os.path.exists(dest_raw_log):
        shutil.copyfile(src_raw_log, dest_raw_log)
    if not os.path.exists(dest_labels):
        shutil.copyfile(src_labels, dest_labels)

    return dest_raw_log, dest_labels


# ==============================================================================
# 2. REGEX EXTRACTION OF RAW LOG FIELDS
# ==============================================================================
# Format: <Date> <Time> <Pid> <Level> <Component>: <Content>
# Example: 081109 203615 148 INFO dfs.DataNode$PacketResponder: PacketResponder 1 for block blk_123 terminating
LOG_PATTERN = re.compile(
    r"^(?P<Date>\d{6})\s+"
    r"(?P<Time>\d{6})\s+"
    r"(?P<Pid>\d+)\s+"
    r"(?P<Level>[A-Z]+)\s+"
    r"(?P<Component>[^:]+):\s*"
    r"(?P<Content>.*)$"
)


def parse_raw_log_line(line: str, line_id: int):
    """
    Applies regex to extract structured header fields and message content.
    """
    line = line.strip()
    match = LOG_PATTERN.match(line)
    if not match:
        return None

    data = match.groupdict()
    # Standardize Timestamp: '081109' + '203615' -> '2008-11-09 20:36:15'
    dt_str = "20" + data["Date"] + data["Time"]
    timestamp = pd.to_datetime(dt_str, format="%Y%m%d%H%M%S", errors="coerce")

    return {
        "LineId": line_id,
        "Timestamp": timestamp,
        "Date": data["Date"],
        "Time": data["Time"],
        "Pid": int(data["Pid"]),
        "Level": data["Level"],
        "Component": data["Component"].strip(),
        "Message": data["Content"].strip(),
    }


# ==============================================================================
# 3. TEMPLATE GENERATION (GENERALIZING DYNAMIC PARAMETERS)
# ==============================================================================
def message_to_template(message: str) -> str:
    """
    Replaces variable parameters (File paths, Block IDs, IPs, Ports, Numbers) with <*> placeholders
    to discover the constant underlying log pattern.
    """
    template = message

    # 1. Replace IP address and optional port: e.g. 10.251.73.220:50010 or /10.251.73.220:50010
    template = re.sub(r"/?\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "<*>", template)

    # 2. Replace HDFS file paths: e.g. /user/root/rand4/_temporary/... or /mnt/hadoop/dfs/data/...
    template = re.sub(r"/(?:[a-zA-Z0-9_\.\-]+/)+[a-zA-Z0-9_\.\-]*", "/<*>", template)

    # 3. Replace Block IDs: e.g. blk_-6952295868487656571 or blk_38865049064139660
    template = re.sub(r"blk_-?\d+", "blk_<*>", template)

    # 4. Replace standalone numbers / sizes / durations
    template = re.sub(r"\b\d+\b", "<*>", template)

    # 5. Collapse repeated block placeholders & generic placeholders
    template = re.sub(r"(blk_<\*>\s*)+", "blk_<*> ", template)
    template = re.sub(r"(<\*>\s*)+", "<*> ", template).strip()
    template = re.sub(r"(<\*>)+", "<*>", template)

    # 6. Normalize whitespace
    template = re.sub(r"\s+", " ", template).strip()

    return template


# ==============================================================================
# 4. FULL PARSING & TEMPLATE ID ASSIGNMENT PIPELINE
# ==============================================================================
def parse_hdfs_log_file(raw_log_path: str, label_csv_path: str):
    """
    Main parser: reads raw log lines, extracts fields, derives templates,
    assigns unique Template IDs, merges labels, and returns a clean DataFrame.
    """
    print(f"Reading raw log file: {raw_log_path}")
    parsed_records = []
    failed_lines = []

    with open(raw_log_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            record = parse_raw_log_line(line, line_id=idx)
            if record:
                # Extract dynamic entities for downstream incident correlation
                record["BlockId"] = (
                    re.search(r"(blk_-?\d+)", record["Message"]).group(1)
                    if re.search(r"(blk_-?\d+)", record["Message"])
                    else None
                )
                record["IP"] = (
                    re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", record["Message"]).group(0)
                    if re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", record["Message"])
                    else None
                )
                # Generate Generalized Template
                record["Template"] = message_to_template(record["Message"])
                parsed_records.append(record)
            else:
                failed_lines.append((idx, line))

    print(f"Total raw lines: {idx}")
    print(f"Successfully parsed: {len(parsed_records)}")
    print(f"Failed lines: {len(failed_lines)}")

    df = pd.DataFrame(parsed_records)

    # Assign deterministic Template IDs (E1, E2, E3, ...) based on frequency
    template_freq = df["Template"].value_counts().reset_index()
    template_freq.columns = ["Template", "Frequency"]
    template_freq["Template_ID"] = [f"E{i+1}" for i in range(len(template_freq))]

    # Map Template_ID back to df
    template_to_id = dict(zip(template_freq["Template"], template_freq["Template_ID"]))
    df["Template_ID"] = df["Template"].map(template_to_id)

    # Merge Ground-Truth Labels if available
    if os.path.exists(label_csv_path):
        df_labels = pd.read_csv(label_csv_path)
        df = df.merge(df_labels, on="BlockId", how="left")
        df["Label"] = df["Label"].fillna("Unknown")
        df["Label_Binary"] = df["Label"].map({"Normal": 0, "Anomaly": 1, "Unknown": -1})
    else:
        df["Label"] = "Unknown"
        df["Label_Binary"] = -1

    return df, template_freq


# ==============================================================================
# 5. VALIDATION & FREQUENCY ANALYSIS
# ==============================================================================
def validate_and_analyze(df: pd.DataFrame, template_freq: pd.DataFrame):
    """Performs validation checks and prints frequency statistics."""
    print("\n" + "=" * 70)
    print("PHASE 5 VALIDATION & FREQUENCY ANALYSIS")
    print("=" * 70)

    # 1. Validation Assertions
    assert len(df) > 0, "Parsed DataFrame is empty!"
    assert df["Timestamp"].isnull().sum() == 0, "Found null timestamps!"
    assert df["Template_ID"].isnull().sum() == 0, "Found missing Template IDs!"
    print(" [x] All Validation Integrity Checks Passed!")

    # 2. Template Distribution
    print(f"\n--- Discovered {len(template_freq)} Unique Log Templates ---")
    print(template_freq.to_string(index=False))

    # 3. Log Level Breakdown
    print("\n--- Log Level Distribution ---")
    print(df["Level"].value_counts())

    # 4. Anomaly Correlation
    print("\n--- Templates Found in Anomalous vs Normal Blocks ---")
    cross_tab = pd.crosstab(df["Template_ID"], df["Label"], margins=True)
    print(cross_tab)


# ==============================================================================
# 6. SAVE ARTIFACTS
# ==============================================================================
def save_artifacts(df: pd.DataFrame, template_freq: pd.DataFrame):
    """Saves parsed dataset and template reference CSVs."""
    parsed_csv_path = os.path.join("data", "processed", "hdfs_parsed.csv")
    templates_csv_path = os.path.join("data", "processed", "hdfs_templates.csv")

    cols_order = [
        "LineId",
        "Timestamp",
        "Level",
        "Component",
        "Message",
        "BlockId",
        "IP",
        "Template_ID",
        "Template",
        "Label",
        "Label_Binary",
    ]
    df_out = df[[c for c in cols_order if c in df.columns]]
    df_out.to_csv(parsed_csv_path, index=False)
    template_freq.to_csv(templates_csv_path, index=False)

    print("\n" + "=" * 70)
    print("SAVED ARTIFACTS")
    print("=" * 70)
    print(f" Parsed dataset saved to:   {os.path.abspath(parsed_csv_path)}")
    print(f" Template metadata saved to: {os.path.abspath(templates_csv_path)}")


# ==============================================================================
# MAIN EXECUTION ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    raw_log_file, labels_file = setup_directories()
    df_parsed, df_templates = parse_hdfs_log_file(raw_log_file, labels_file)
    validate_and_analyze(df_parsed, df_templates)
    save_artifacts(df_parsed, df_templates)
