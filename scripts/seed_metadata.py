"""Seed Postgres metadata from the files already in S3."""
import os, re
import boto3
import psycopg
 
DATASETS = [
    {
        "name": "opsnet",
        "description": "FAA Operations Network — daily airport operations",
        "source_url": "https://aspm.faa.gov/opsnet/",
        "refresh_cadence": "daily",
        "license": "U.S. Government Work",
        "keywords": ["operations", "departures", "arrivals", "ops", "airport"],
    },
    {
        "name": "bts_on_time",
        "description": "BTS Airline On-Time Performance",
        "source_url": "https://www.transtats.bts.gov/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["on time", "delays", "flight", "airline", "performance"],
    },
    # ... add the remaining 6 of your top 8 datasets here
]
 
DB_URL = os.getenv("DATABASE_URL")
BUCKET = os.getenv("S3_BUCKET_RAW", "volanno-aviation-data-raw")
 
s3 = boto3.client("s3",
    endpoint_url=os.getenv("S3_ENDPOINT_URL"),
    aws_access_key_id=os.getenv("S3_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("S3_SECRET_KEY"))
 
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
 
with psycopg.connect(DB_URL, autocommit=True) as conn, conn.cursor() as cur:
    dataset_ids = {}
    for ds in DATASETS:
        cur.execute("""
            INSERT INTO datasets (name, description, source_url,
                                  refresh_cadence, license, keywords)
            VALUES (%(name)s, %(description)s, %(source_url)s,
                    %(refresh_cadence)s, %(license)s, %(keywords)s)
            ON CONFLICT (name) DO UPDATE
              SET keywords = EXCLUDED.keywords,
                  description = EXCLUDED.description
            RETURNING id
        """, ds)
        dataset_ids[ds["name"]] = cur.fetchone()[0]
 
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            ds_name = key.split("/")[0]
            if ds_name not in dataset_ids:
                continue
            m = DATE_RE.search(key)
            cur.execute("""
                INSERT INTO files (dataset_id, s3_key, s3_bucket,
                                   size_bytes, file_date)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (s3_bucket, s3_key) DO NOTHING
            """, (dataset_ids[ds_name], key, BUCKET, obj["Size"],
                  m.group(1) if m else None))
