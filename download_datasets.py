import kagglehub

# Download latest version of LogHub HDFS dataset
print("Downloading dataset from Kaggle...")
path = kagglehub.dataset_download("ayenuryrr/loghub-hdfs-hadoop-distributed-file-system-data")

print("Path to dataset files:", path)



