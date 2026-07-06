"""Seed Postgres metadata from the files already in S3."""
from pathlib import Path
import os, re
import boto3
import psycopg
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / "infra" / ".env"
load_dotenv(dotenv_path=ENV_PATH)
MONTH = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

def expand_years(keywords):
    years = sorted(int(k) for k in keywords if k.isdigit() and len(k) == 4) # Checks if start and end years exist and sorts them

    expanded = []
    if len(years) >= 2:
        start, end = years[0], years[-1] 
        expanded.extend(str(y) for y in range(start, end + 1)) # Expands the range between start and end years

    # Add non-year keywords
    expanded.extend(k for k in keywords if not (k.isdigit() and len(k) == 4))

    return expanded

def month_key(month):
    return MONTH[month]

def expand_months(keywords):
    months = [k for k in keywords if k in MONTH]
    months.sort(key=month_key)
    start, end = months[0], months[-1]
    indexes = [k for k in range(MONTH[start], MONTH[end] + 1)]
    expanded = []
    for month, index in MONTH.items():
        if index in indexes:
            expanded.append(month)
    expanded.extend(k for k in keywords if k not in MONTH)
    return expanded


DATASETS = [
    {
        "name": "bts_nts_fatalities_by_mode_1960_to_2025",
        "description": "NTS Transportation Fatalities by mode of transport",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "transportation", "fatalities", "nts", "statistics", "mode"])

    },
    {
        "name": "bts_nts_us_oil_gas_pipeline_mileage_1960_to_2025",
        "description": "NTS U.S. Oil and Gas Pipeline Mileage 1960 to 2025",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "transportation", "mileage", "nts", "statistics", "pipeline", "gas", "oil", "us"])

    },
    {
        "name": "bts_nts_us_air_carrier_ga_fleet_1965_to_2025",
        "description": "NTS Air Carrier and General Aviation Fleet 1960 to 2025 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1965", "2025", "bts", "national", "us", "nts", "transportation", "statistics", "air", "carrier", "general", "aviation", "fleet"])

    },
    {
        "name": "bts_nts_highway_noise_barrier_construction_1963_to_2025",
        "description": "NTS Highway Noise Barrier Construction 1963 to 2025 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1963", "2025", "us", "bts", "national", "highway", "nts", "transportation", "statistics", "noise", "barrier", "construction"])

    },
    {
        "name": "bts_nts_us_co2_energy_sector_1975_to_2025",
        "description": "NTS U.S. Carbon Dioxide Emissions from Energy Use by Sector",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1975", "2025", "us", "bts", "national", "carbon", "nts", "transportation", "statistics", "dioxide", "co2", "energy", "emissions", "sector"])

    },
    {
        "name": "bts_nts_certificated_air_carrier_fuel_consumption_travel_1960_to_2025",
        "description": "NTS Certificated Air Carrier Fuel Consumption and Travel 1960 to 2025 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "nts", "transportation", "statistics", "certificated", "air", "carrier", "fuel", "consumption", "travel"])

    },
    {
        "name": "bts_nts_motor_vehicle_safety_1960_to_2025",
        "description": "NTS Certificated Air Carrier Fuel Consumption and Travel 1960 to 2025 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "motor", "nts", "transportation", "statistics", "vehicle", "safety", "fatalities", "fatality"])

    },
    {
        "name": "bts_nts_motor_vehicle_fatalities_vmt_rates_by_highway_functional_system",
        "description": "NTS Motor Vehicle Fatalities, Vehicle-Miles, and Associated Rates by Highway Functional System data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1980", "2024", "bts", "nts", "transportation", "statistics", "motor", "vehicle", "fatalities", "fatality", "vehicle-miles", "associated", "rates", "highway", "functional", "system"])

    },
    { # 10 nts
        "name": "bts_nts_annual_wasted_fuel_due_to_congestion_1982_to_2024",
        "description": "NTS Annual Wasted Fuel Due to Congestion 1982 to 2024 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1982", "2024", "bts", "nts", "transportation", "statistics", "annual", "wasted", "waste", "fuel", "congestion"])

    },
    {
        "name": "bts_latch_2017_transferability_statistics",
        "description": "2017 Local Area Transportation Characteristics for Households statistics",
        "source_url": "https://www.bts.gov/latch/latch-data",
        "refresh_cadence": "static",
        "license": "Public domain", # All files are public
        "keywords": ["bts", "local", "area", "transportation", "home", "latch", "household", "characteristics", "2017", "local area transportation characteristics for households"]

    },
    {
        "name": "bts_nhts_2022_dataset_hhv2pub",
        "description": "2022 National Household Travel data Version 2",
        "source_url": "https://nhts.ornl.gov/downloads",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["national", "household travel", "version 2", "hhv2pub", "public", "2022", "survey", "nhts", "national household travel survey"]
    },
    {
        "name": "bts_ntd_2026_complete_monthly_ridership",
        "description": "2026 Monthly Ridership Time Series data",
        "source_url": "https://www.transit.dot.gov/ntd/ntd-data",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "monthly", "complete", "ridership", "ntd", "national transit", "complete monthly ridership"]
    },
    {
        "name": "bts_nhtsa_fars_2024_national_acc",
        "description": "2024 National NHTSA ACC Fatality Analysis Report",
        "source_url": "https://www.nhtsa.gov/file-downloads?p=nhtsa/downloads/FARS/2024/National/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2024", "far", "fatality", "fatalities", "nhtsa", "acc", "adaptive", "cruise", "control", "national", "fatality", "analysis", "reporting", "national", "highway", "traffic", "safety", "administration"]
    },
    {
        "name": "bts_commute_2016_to_2020_acs_to_work_table_1",
        "description": "2016-2020 U.S. and Puerto Rico commute to work data",
        "source_url": "https://www.census.gov/topics/employment/commuting/data/tables.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["2016", "2020", "2016-2020", "acs", "commute", "U.S.", "Puerto Rico", "table 1", "1st table", "first"])
    },
    {
        "name": "bts_phmsa_mile_and_facility_data_ungs_2025",
        "description": "2025 PHMSA Underground Natural Gas data",
        "source_url": "https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2025", "underground", "natural gas", "ungs", "gas", "phmsa", "pipeline", "and", "hazardous", "materials", "safety", "administration"]
    },
    {
        "name": "bts_afdc_alabama_ev",
        "description": "2017-Present PHMSA Underground Natural Gas data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["alabama", "ev", "electric", "electrical", "vehicle", "afdc", "alternative", "fuel"]
    },
    {
        "name": "bts_tsi",
        "description": "VTS Transportation Services Index (passenger and freight information)",
        "source_url": "https://data.bts.gov/Research-and-Statistics/Transportation-Services-Index-and-Seasonally-Adjus/bw6n-ddqk/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2000", "2026","bts", "tsi", "freight", "passenger", "volume", "transportation", "services", "index"])
    },
    {
        "name": "bts_nhtsa_fars_api_list_2014_to_2015",
        "description": "VTS Transportation Services Index (passenger and freight information)",
        "source_url": "https://crashviewer.nhtsa.dot.gov/crashviewer/crashapi",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2014", "2015", "2014-2015", "api", "far", "nhtsa", "national", "fatality", "fatalities", "analysis", "reporting", "highway", "traffic", "safety", "administration", "crash", "list", "crash", "list"]
    },
    {
        "name": "bts_commute_2011_to_2015_acs_to_work_table_1",
        "description": "2011-2015 U.S. and Puerto Rico commute to work data",
        "source_url": "https://www.census.gov/topics/employment/commuting/guidance/flows.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["2011", "2015", "2011-2015", "acs", "commute", "u.s.", "puerto", "rico", "table", "1", "1st", "first"])
    },
    {
        "name": "bts_fta_fred_public_transit_ridership_unlinked_passenger_trips",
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
    },
    {
        "name": "faa_airport_capacity_profiles_national_static_2014",
        "description": "2014 FAA Airport Capacity Profiles data",
        "source_url": "https://www.dfwairport.com/business/about/stats/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["faa", "airport", "capacity", "profiles", "national", "static", "july", "2014"]
    },
    {
        "name": "fra_stb_rail_service_carrier_data_weekly_national_2017_2026",
        "description": "STB Class 1 Rail Carrier Weekly data",
        "source_url": "https://www.stb.gov/reports-data/rail-service-data/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": expand_years(["stb", "surface", "transportation", "board", "rail", "service", "carrier", "weekly", "national", "class", "1", "i", "roads", "2017", "2026"])
    },
    {
        "name": "fra_rail_equipment_accident_incident_form_54_data",
        "description": "FRA Rail Equipment Accident/Incident Data (Form 54) data",
        "source_url": "https://data.transportation.gov/Railroads/Rail-Equipment-Accident-Incident-Data-Form-54-/85tf-25kj/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "rail", "accident", "incident", "form", "54"]
    },
    {
        "name": "fry_ferry_golden_gate_ferry_schedule",
        "description": "FRY Ferry Golden Gate schedule document",
        "source_url": "https://www.goldengate.org/ferry/route-schedule/sausalito-san-francisco/?backurl=%2Fferry%2Fschedules-maps%2F",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fry", "ferry", "golden", "gate", "schedule", "sausalito", "san francisco", "angel island", "larkspur", "tiburon"]
    },
    {
        "name": "fry_mbta_charleston_ferry_weekday_schedule",
        "description": "MBTA Charleston Ferry Schedule document",
        "source_url": "https://www.mbta.com/schedules/Boat-F4/timetable",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fry", "mbta", "massachusetts", "bay", "transportation", "authority", "ferry", "charleston", "schedule", "weekday", "long wharf"]
    },
    {
        "name": "fry_steamship_authority_schedule_june_to_september_woods_hole_and_marthas_vineyard",
        "description": "Ferry Steamship Authority Martha's Vineyard Ferry Schedule from June to September",
        "source_url": "https://www.steamshipauthority.com/schedules",
        "refresh_cadence": "seasonal",
        "license": "Public domain",
        "keywords": expand_months(["fry", "steamship", "authority", "woods hole", "martha's vineyard", "ferry", "schedule", "june", "september", "2026"])
    },
    {
        "name": "fry_bts_ncfo_operator_us_national_2024",
        "description": "Ferry BTS NCFO U.S. National 2024 Operator data",
        "source_url": "https://www.bts.gov/NCFO",
        "refresh_cadence": "biennial",
        "license": "Public domain",
        "keywords": ["fry", "bts", "ncfo", "national", "census", "ferry", "operators", "us", "2024"]
    },
    {
        "name": "fry_marad_vessel_us_flagged_fleet_list_january_2026",
        "description": "Ferry MARAD U.S. Flagged Fleet January 2026 data",
        "source_url": "https://www.maritime.dot.gov/data-reports/us-flag-fleet-CY-2026",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["fry", "marad", "us", "maritime", "administration", "vessel", "fleet", "flagged", "january", "list", "2026"]
    },
    {
        "name": "fry_usace_wcsc_wtlus_consolidated_report_2023",
        "description": "Ferry USACE WCSC WTLUS Vessel Consolidated 2023 Report",
        "source_url": "https://www.iwr.usace.army.mil/About/Technical-Centers/WCSC-Waterborne-Commerce-Statistics-Center/WCSC-Vessel-Characteristics/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["fry", "usace", "wcsc", "wtlus", "us", "army", "corps", "engineers", "waterborne", "commerce", "statistics", "center", "vessel", "transportation", "lines", "consolidated", "report", "2023"]
    },
    {
        "name": "fry_bts_transit_safety_incidents_us_national",
        "description": "Ferry BTS Transit Safety data by Mode for all Reported Incidents",
        "source_url": "https://www.bts.gov/content/transit-safety-data-modea-all-reported-incidentsb",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["fry", "bts", "transit", "safety", "mode", "us", "incidents", "reported", "1990", "2024"]
    },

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
