import os
import kagglehub
import pandas as pd


def load_hdfs_sample():
    """
    Download/retrieve HDFS dataset and load the 2k structured log CSV into a pandas DataFrame.
    """
    print("=" * 60)
    print("1. Fetching dataset path from Kaggle cache...")
    dataset_path = kagglehub.dataset_download(
        "ayenuryrr/loghub-hdfs-hadoop-distributed-file-system-data"
    )
    print(f"   Dataset Location: {dataset_path}")

    # Define path to the 2k structured logs CSV
    csv_file = os.path.join(dataset_path, "HDFS_2k", "HDFS_2k.log_structured.csv")
    print(f"2. Loading CSV file: {csv_file}")

    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"CSV file not found at: {csv_file}")

    # Read structured log file with pandas
    df = pd.read_csv(csv_file)

    print("=" * 60)
    print(f"Dataset Loaded Successfully! Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print("=" * 60)

    print("\n--- Column Names ---")
    print(list(df.columns))

    print("\n--- Preview of First 5 Rows ---")
    print(df.head())

    print("\n--- Dataset Info Summary ---")
    print(df.info())

    return df


if __name__ == "__main__":
    df = load_hdfs_sample()
