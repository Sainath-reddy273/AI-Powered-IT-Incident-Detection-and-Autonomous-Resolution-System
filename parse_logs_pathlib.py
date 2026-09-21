"""
PHASE 5: LOG PARSING MODULE (Pathlib Edition)
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

from pathlib import Path
import re
import kagglehub
import pandas as pd


# ==============================================================================
# 1. FILE DISCOVERY & PATH RESOLUTION
# ==============================================================================
def discover_files(root: Path):
    """Recursively discover all files under the given directory using pathlib."""
    if not root.exists():
        raise FileNotFoundError(f"Directory not found: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Expected a directory: {root}")

    files = [path for path in root.rglob("*") if path.is_file()]
    print(f"\nDiscovered {len(files)} files under: {root}")

    for path in files:
        relative_path = path.relative_to(root)
        size_mb = path.stat().st_size / (1024 * 1024)
        print(
            f"  |-- {relative_path} | "
            f"Extension: {path.suffix or '[no extension]'} | "
            f"Size: {size_mb:.2f} MB"
        )
    return files


def identify_hdfs_log_file(files: list[Path]) -> Path:
    """Finds and returns the actual raw HDFS log file."""
    # Filter files with .log suffix
    log_files = [p for p in files if p.suffix.lower() == ".log"]

    # Select the HDFS_2k sample for development / testing
    hdfs_2k_candidates = [p for p in log_files if "HDFS_2k" in p.name]
    if hdfs_2k_candidates:
        return hdfs_2k_candidates[0]

    if log_files:
        return log_files[0]

    raise FileNotFoundError("No .log file found in discovered files!")


# ==============================================================================
# 2. LOG REGEX PATTERN & LINE PARSER
# ==============================================================================
LOG_HEADER_REGEX = re.compile(
    r"^(?P<Date>\d{6})\s+"
    r"(?P<Time>\d{6})\s+"
    r"(?P<Pid>\d+)\s+"
    r"(?P<Level>[A-Z]+)\s+"
    r"(?P<Component>[^:]+):\s*"
    r"(?P<Message>.*)$"
)


def parse_raw_line(line: str, line_id: int):
    """Extracts structured header fields and message content from a raw log string."""
    line = line.strip()
    match = LOG_HEADER_REGEX.match(line)
    if not match:
        return None

    data = match.groupdict()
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
        "Message": data["Message"].strip(),
    }


# ==============================================================================
# 3. TEMPLATE EXTRACTION WITH DYNAMIC PARAMETER MASKING
# ==============================================================================
def message_to_template(message: str) -> str:
    """Masks dynamic entities to generalize log statements into canonical templates."""
    template = message

    # 1. Mask IP address & port: e.g. 10.251.73.220:50010 or /10.251.43.115 -> <IP>:<PORT> or <*>
    template = re.sub(r"/?\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "<*>", template)

    # 2. Mask HDFS file paths: e.g. /user/root/rand4/_temporary/... -> /<*>
    template = re.sub(r"/(?:[a-zA-Z0-9_\.\-]+/)+[a-zA-Z0-9_\.\-]*", "/<*>", template)

    # 3. Mask Block IDs: e.g. blk_38865049064139660 -> blk_<*>
    template = re.sub(r"blk_-?\d+", "blk_<*>", template)

    # 4. Mask Standalone Numbers (sizes, counts)
    template = re.sub(r"\b\d+\b", "<*>", template)

    # 5. Clean & collapse placeholders
    template = re.sub(r"(blk_<\*>\s*)+", "blk_<*> ", template)
    template = re.sub(r"(<\*>\s*)+", "<*> ", template).strip()
    template = re.sub(r"(<\*>)+", "<*>", template)
    template = re.sub(r"\s+", " ", template).strip()

    return template


# ==============================================================================
# 4. FULL PARSING PIPELINE
# ==============================================================================
def run_parsing_pipeline():
    # Step 5.2: Locate dataset
    dataset_path_str = kagglehub.dataset_download(
        "ayenuryrr/loghub-hdfs-hadoop-distributed-file-system-data"
    )
    dataset_root = Path(dataset_path_str)

    # Step 5.3: Discover files
    files = discover_files(dataset_root)

    # Step 5.4: Identify raw HDFS log file
    hdfs_log_path = identify_hdfs_log_file(files)
    print(f"\n[Identified HDFS Log File]: {hdfs_log_path}")
    print(f"Exists: {hdfs_log_path.exists()} | Is file: {hdfs_log_path.is_file()}")

    # Step 5.5: Inspect sample lines
    print("\n--- FIRST 5 RAW LINES ---")
    with hdfs_log_path.open("r", encoding="utf-8", errors="replace") as f:
        for i in range(5):
            print(f"Line {i+1}: {f.readline().rstrip()}")

    # Step 5.6 - 5.9: Parse raw logs into DataFrame
    parsed_records = []
    with hdfs_log_path.open("r", encoding="utf-8", errors="replace") as f:
        for idx, line in enumerate(f, start=1):
            rec = parse_raw_line(line, line_id=idx)
            if rec:
                # Extract dynamic entities
                blk = re.search(r"(blk_-?\d+)", rec["Message"])
                rec["BlockId"] = blk.group(1) if blk else None

                ip = re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", rec["Message"])
                rec["IP"] = ip.group(0) if ip else None

                # Generate template
                rec["Template"] = message_to_template(rec["Message"])
                parsed_records.append(rec)

    df = pd.DataFrame(parsed_records)

    # Step 5.12: Assign Template IDs
    tmpl_counts = df["Template"].value_counts().reset_index()
    tmpl_counts.columns = ["Template", "Frequency"]
    tmpl_counts["Template_ID"] = [f"E{i+1}" for i in range(len(tmpl_counts))]

    tmpl_map = dict(zip(tmpl_counts["Template"], tmpl_counts["Template_ID"]))
    df["Template_ID"] = df["Template"].map(tmpl_map)

    # Check for labels file
    label_candidates = [p for p in files if p.name == "anomaly_label.csv"]
    if label_candidates:
        labels_file = label_candidates[0]
        df_labels = pd.read_csv(labels_file)
        df = df.merge(df_labels, on="BlockId", how="left")
        df["Label"] = df["Label"].fillna("Unknown")
        df["Label_Binary"] = df["Label"].map({"Normal": 0, "Anomaly": 1, "Unknown": -1})
    else:
        df["Label"] = "Unknown"
        df["Label_Binary"] = -1

    # Step 5.13: Analysis
    print("\n--- PARSING METRICS ---")
    print(f"Total Rows Parsed:       {len(df)}")
    print(f"Unique Templates Found:  {len(tmpl_counts)}")
    print("\n--- TOP 5 MOST FREQUENT TEMPLATES ---")
    print(tmpl_counts.head(5).to_string(index=False))

    # Step 5.14: Validation
    assert len(df) == 2000, "Validation failed on row count!"
    assert df["Timestamp"].isnull().sum() == 0, "Validation failed on timestamps!"
    assert df["Template_ID"].isnull().sum() == 0, "Validation failed on template IDs!"
    print("\n[x] All Validation Checks Passed Successfully!")

    # Step 5.15: Save with pathlib
    processed_dir = Path("data") / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    output_csv = processed_dir / "hdfs_parsed.csv"
    template_csv = processed_dir / "hdfs_templates.csv"

    cols_order = [
        "LineId", "Timestamp", "Level", "Component", "Message",
        "BlockId", "IP", "Template_ID", "Template", "Label", "Label_Binary"
    ]
    df[cols_order].to_csv(output_csv, index=False)
    tmpl_counts.to_csv(template_csv, index=False)

    print(f"\nSaved parsed dataset to:   {output_csv.resolve()}")
    print(f"Saved template dictionary: {template_csv.resolve()}")
    print(f"File exists: {output_csv.exists()} | Size: {output_csv.stat().st_size / 1024:.2f} KB")

    return df, tmpl_counts


if __name__ == "__main__":
    run_parsing_pipeline()
