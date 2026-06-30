"""Seed Postgres metadata from the files already in S3."""
from pathlib import Path
import os, re
import boto3
import psycopg
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / "infra" / ".env"
load_dotenv(dotenv_path=ENV_PATH)

def expand_years(keywords):
    years = sorted(int(k) for k in keywords if k.isdigit() and len(k) == 4) # Checks if start and end years exist and sorts them

    expanded = []
    if len(years) >= 2:
        start, end = years[0], years[-1] 
        expanded.extend(str(y) for y in range(start, end + 1)) # Expands the range between start and end years

    # Add non-year keywords
    expanded.extend(k for k in keywords if not (k.isdigit() and len(k) == 4))

    return expanded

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
        "keywords": ["local", "area", "transportation", "home", "latch", "household", "characteristics", "2017", "local area transportation characteristics for households"]

    },
    {
        "name": "nhts_2022_dataset_hhv2pub",
        "description": "2022 National Household Travel data Version 2",
        "source_url": "https://nhts.ornl.gov/downloads",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["national", "household travel", "version 2", "hhv2pub", "public", "2022", "survey", "nhts", "national household travel survey"]
    },
    {
        "name": "ntd_2026_complete_monthly_ridership",
        "description": "2026 Monthly Ridership Time Series data",
        "source_url": "https://www.transit.dot.gov/ntd/ntd-data",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "monthly", "complete", "ridership", "ntd", "national transit", "complete monthly ridership"]
    },
    {
        "name": "nhtsa_fars_2024_national_acc",
        "description": "2024 National NHTSA ACC Fatality Analysis Report",
        "source_url": "https://www.nhtsa.gov/file-downloads?p=nhtsa/downloads/FARS/2024/National/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2024", "far", "fatality", "nhtsa", "acc", "adaptive", "cruise", "control", "national", "fatality", "analysis", "reporting", "national", "highway", "traffic", "safety", "administration"]
    },
    {
        "name": "commute_2016_to_2020_acs_to_work_table_1",
        "description": "2016-2020 U.S. and Puerto Rico commute to work data",
        "source_url": "https://www.census.gov/topics/employment/commuting/data/tables.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["2016", "2020", "2016-2020", "acs", "commute", "U.S.", "Puerto Rico", "table 1", "1st table", "first"])
    },
    {
        "name": "phmsa_mile_and_facility_data_ungs_2025",
        "description": "2025 PHMSA Underground Natural Gas data",
        "source_url": "https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2025", "underground", "natural gas", "ungs", "gas", "phmsa", "pipeline", "and", "hazardous", "materials", "safety", "administration"]
    },
    {
        "name": "afdc_alabama_ev",
        "description": "2017-Present PHMSA Underground Natural Gas data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["alabama", "ev", "electric", "electrical", "vehicle", "afdc", "alternative", "fuel"]
    },
    {
        "name": "tsi",
        "description": "VTS Transportation Services Index (passenger and freight information)",
        "source_url": "https://data.bts.gov/Research-and-Statistics/Transportation-Services-Index-and-Seasonally-Adjus/bw6n-ddqk/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["tsi", "freight", "passenger", "volume", "transportation", "transportation", "services", "index"]
    },
    {
        "name": "nhtsa_fars_api_list",
        "description": "VTS Transportation Services Index (passenger and freight information)",
        "source_url": "https://crashviewer.nhtsa.dot.gov/crashviewer/crashapi",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["api", "far", "nhtsa", "national", "fatality", "analysis", "reporting", "highway", "traffic", "safety", "administration", "crash", "list", "crash", "list"]
    },
    {
        "name": "commute_2011_to_2015_acs_to_work_table_1",
        "description": "2011-2015 U.S. and Puerto Rico commute to work data",
        "source_url": "https://www.census.gov/topics/employment/commuting/guidance/flows.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["2011", "2015", "2011-2015", "acs", "commute", "u.s.", "puerto", "rico", "table", "1", "1st", "first"])
    },
    {
        "name": "fta_fred_public_transit_ridership_unlinked_passenger_trips",
        "description": "FTA/FRED public transit ridership data",
        "source_url": "https://fred.stlouisfed.org/series/TRANSIT",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fred", "fta", "federal", "reserve", "economic", "data", "unlinked", "passenger", "trips", "public", "transit", "ridership"]
    },
    {
        "name": "bts_freight_indicators_supply_chain_trucking_rail_monthly",
        "description": "BTS Supply Chain and Freight Indicators data",
        "source_url": "https://data.bts.gov/Research-and-Statistics/Supply-Chain-and-Freight-Indicators/y5ut-ibwt/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["bts", "freight", "indicator", "supply", "chain", "trucking", "rail", "monthly"]
    },
    {
        "name": "faa_data_gov_ntad_aviation_facilities",
        "description": "NTAD Aviation Facility data",
        "source_url": "https://catalog.data.gov/dataset/aviation-facilities?from_hint=eyJxIjoiRkFBIE5hdGlvbmFsIiwic29ydCI6InJlbGV2YW5jZSJ9",
        "refresh_cadence": "mixed",
        "license": "Public domain",
        "keywords": ["gov", "ntad", "faa", "aviation", "facilities", "national", "transportation", "atlas", "database"]
    },
    {
        "name": "dfw_airport_dallas_passenger_stats_may_2026_monthly",
        "description": "NTAD Aviation Facility data",
        "source_url": "https://catalog.data.gov/dataset/aviation-facilities?from_hint=eyJxIjoiRkFBIE5hdGlvbmFsIiwic29ydCI6InJlbGV2YW5jZSJ9",
        "refresh_cadence": "mixed",
        "license": "Public domain",
        "keywords": ["dfw", "dallas", "fort", "worth", "international", "airport", "passenger", "may", "2026"]
    }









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
