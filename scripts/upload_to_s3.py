"""Bulk upload local datasets to MinIO/S3."""
import os
from pathlib import Path
import boto3
from botocore.exceptions import ClientError
 
DATA_SEEDS = Path(__file__).parent.parent / "data_seeds"
BUCKET = os.getenv("S3_BUCKET_RAW", "volanno-aviation-data-raw")
 
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("S3_ENDPOINT_URL", "http://localhost:9000"),
    aws_access_key_id=os.getenv("S3_ACCESS_KEY", "AKIAQKL6IPB36QMXH3GJ"),
    aws_secret_access_key=os.getenv("S3_SECRET_KEY", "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"),
)
 
try:
    s3.head_bucket(Bucket=BUCKET)
except ClientError:
    s3.create_bucket(Bucket=BUCKET)
    print(f"Created bucket {BUCKET}")
 
uploaded = 0
for path in DATA_SEEDS.rglob("*"): # Recursively finds all paths to files
    if path.is_file():
        key = str(path.relative_to(DATA_SEEDS)).replace("\\", "/")
        s3.upload_file(str(path), BUCKET, key)
        print(f"Uploaded {key}")
        uploaded += 1
 
print(f"\nDone. Uploaded {uploaded} files to s3://{BUCKET}/")

