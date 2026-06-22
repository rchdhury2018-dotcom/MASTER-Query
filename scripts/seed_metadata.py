"""Seed Postgres metadata from the files already in S3."""
from pathlib import Path
import os, re
import boto3
import psycopg
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / "infra" / ".env"
load_dotenv(dotenv_path=ENV_PATH)
print("DATABASE_URL =", os.getenv("DATABASE_URL"))
 
DATASETS = [
    {
        "name": "nts_fatalities_by_mode",
        "description": "NTS Transportation Fatalities by mode of transport",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": ["national", "transportation", "fatalities", "nts", "mode"]

    },
    {
        "name": "latch_2017_transferability_statistics",
        "description": "2017 Local Area Transportation Characteristics for Households statistics",
        "source_url": "https://www.bts.gov/latch/latch-data",
        "refresh_cadence": "static",
        "license": "Public domain", # All files are public
        "keywords": ["local", "area", "transportation", "home", "latch", "household", "characteristics", "2017", "recent", "local area transportation characteristics for households"]

    },
    {
        "name": "nhts_2022_datasets",
        "description": "2022 National Household Travel data",
        "source_url": "https://nhts.ornl.gov/downloads",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["national", "household travel", "personal travel", "2022", "survey", "nhts", "recent", "national household travel survey"]
    },
    {
        "name": "ntd_2026_complete_monthly_ridership",
        "description": "2026 Monthly Ridership Time Series data",
        "source_url": "https://www.transit.dot.gov/ntd/ntd-data",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "monthly", "complete", "ridership", "ntd", "national transit", "complete monthly ridership", "recent"]
    },
    {
        "name": "nhtsa_fars_2024_national",
        "description": "2024 National NHTSA Fatality Analysis Report",
        "source_url": "https://www.nhtsa.gov/file-downloads?p=nhtsa/downloads/FARS/2024/National/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2024", "far", "fatality", "nhtsa", "national", "fatality analysis", "fatality analysis reporting", "national highway traffic safety administration", "recent"]
    },
    {
        "name": "commute_2020_acs",
        "description": "2016-2020 U.S. and Puerto Rico commute data",
        "source_url": "https://www.census.gov/topics/employment/commuting/data/tables.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2016", "2020", "acs", "commute", "U.S.", "Puerto Rico", "recent"]
    },
    {
        "name": "phmsa_mile_and_facility_data_ungs",
        "description": "2017-Present PHMSA Underground Natural Gas data",
        "source_url": "https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["recent", "underground", "natural gas", "ungs", "gas", "phmsa", "pipeline and hazardous materials safety administration"]
    },
    {
        "name": "afdc_alabama_ev",
        "description": "2017-Present PHMSA Underground Natural Gas data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["alabama", "ev", "electric vehicle", "electrical vehicle", "afdc", "alternative fuel"]
    },
    {
        "name": "tsi",
        "description": "VTS Transportation Services Index (passenger and freight information)",
        "source_url": "https://data.bts.gov/Research-and-Statistics/Transportation-Services-Index-and-Seasonally-Adjus/bw6n-ddqk/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["tsi", "volume of freight", "volume of passenger", "transportation", "freight", "passenger", "recent", "transportation services index"]
    },
    {
        "name": "nhtsa_fars_api_list",
        "description": "VTS Transportation Services Index (passenger and freight information)",
        "source_url": "https://crashviewer.nhtsa.dot.gov/crashviewer/crashapi",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["api", "far", "nhtsa", "national", "fatality", "fatality analysis", "fatality analysis reporting", "national highway traffic safety administration", "crash", "list", "crash list"]
    }






    # ... add the remaining 6 of your top 8 datasets here
]



DB_URL = os.getenv("DATABASE_URL")
print(DB_URL)
BUCKET = os.getenv("S3_BUCKET_RAW", "volanno-aviation-data-raw")
print(BUCKET)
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
