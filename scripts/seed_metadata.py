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
        "description": "BTS National Transportation Statistics(NTS) Transportation Fatalities by Mode (1960–2025)",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "transportation", "fatalities", "nts", "statistics", "mode"])

    },
    {
        "name": "bts_nts_us_oil_gas_pipeline_mileage_1960_to_2025",
        "description": "BTS National Transportation Statistics(NTS) U.S. Oil and Gas Pipeline Mileage (1960-2025) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "transportation", "mileage", "nts", "statistics", "pipeline", "gas", "oil", "us", "u.s.", "united", "states"])

    },
    {
        "name": "bts_nts_us_air_carrier_ga_fleet_1965_to_2025",
        "description": "BTS National Transportation Statistics(NTS) U.S. Air Carrier and General Aviation Fleet (1960-2025) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1965", "2025", "bts", "national", "us", "u.s.", "united", "states", "nts", "transportation", "statistics", "air", "carrier", "general", "aviation", "fleet"])

    },
    {
        "name": "bts_nts_highway_noise_barrier_construction_1963_to_2025",
        "description": "BTS National Transportation Statistics(NTS) U.S. Highway Noise Barrier Construction Statistics (1963–2025) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1963", "2025", "us", "u.s.", "united", "states", "bts", "national", "highway", "nts", "transportation", "statistics", "noise", "barrier", "construction"])

    },
    {
        "name": "bts_nts_us_co2_energy_sector_1975_to_2025",
        "description": "BTS National Transportation Statistics (NTS) U.S. Carbon Dioxide Emissions from Energy Use by Sector from (1975-2025) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1975", "2025", "us", "u.s.", "united", "states", "bts", "national", "carbon", "nts", "transportation", "statistics", "dioxide", "co2", "energy", "emissions", "sector"])

    },
    {
        "name": "bts_nts_certificated_air_carrier_fuel_consumption_travel_1960_to_2025",
        "description": "BTS National Transportation Statistics (NTS) Certificated Air Carrier Fuel Consumption and Travel from (1960-2025) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "nts", "transportation", "statistics", "certificated", "air", "carrier", "fuel", "consumption", "travel"])

    },
    {
        "name": "bts_nts_motor_vehicle_safety_1960_to_2025",
        "description": "BTS National Transportation Statistics (NTS) Motor Vehicle Safety and Fatality Data (1960–2025)",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "motor", "nts", "transportation", "statistics", "vehicle", "safety", "fatalities", "fatality"])

    },
    {
        "name": "bts_nts_motor_vehicle_fatalities_vmt_rates_by_highway_functional_system",
        "description": "BTS National Transportation Statistics (NTS) Motor Vehicle Fatalities, Vehicle-Miles, and Associated Rates by Highway Functional System (1980-2024) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1980", "2024", "bts", "nts", "transportation", "statistics", "motor", "vehicle", "fatalities", "fatality", "vehicle-miles", "associated", "rates", "highway", "functional", "system"])

    },
    { # 10 nts
        "name": "bts_nts_annual_wasted_fuel_due_to_congestion_1982_to_2024",
        "description": "BTS National Transportation Statistics (NTS) Annual Wasted Fuel Due to Congestion (1982-2024) data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1982", "2024", "bts", "nts", "transportation", "statistics", "annual", "wasted", "waste", "fuel", "congestion"])

    },
    {
        "name": "bts_latch_2017_transferability_statistics",
        "description": "BTS National Household Travel Survey (NHTS): 2017 Local Area Transportation Characteristics by Household (LATCH) statistics",
        "source_url": "https://www.bts.gov/latch/latch-data",
        "refresh_cadence": "static",
        "license": "Public domain", # All files are public
        "keywords": ["bts", "local", "area", "transportation", "home", "latch", "household", "characteristics", "2017", "nhts", "national", "household", "travel", "survey", "statistics"]

    },
    {
        "name": "bts_nhts_2022_dataset_hhv2pub",
        "description": "BTS National Household Travel Survey (NHTS): 2022 Public Data (HHV2PUB Version 2)",
        "source_url": "https://nhts.ornl.gov/downloads",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["national", "household", "travel", "version", "2", "hhv2pub", "public", "2022", "survey", "nhts", "survey"]
    },
    {
        "name": "bts_ntd_2026_complete_monthly_ridership",
        "description": "BTS National Transit Database (NTD): Complete Monthly Ridership Data (2026)",
        "source_url": "https://www.transit.dot.gov/ntd/ntd-data",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "monthly", "complete", "ridership", "ntd", "national transit", "complete monthly ridership", "bts"]
    },
    {
        "name": "bts_nhtsa_fars_2024_acc",
        "description": "BTS National Highway Traffic Safety Administration (NHTSA) Fatality Analysis Reporting System (FARS): 2024 Adaptive Cruise Control (ACC) Fatality Data",
        "source_url": "https://www.nhtsa.gov/file-downloads?p=nhtsa/downloads/FARS/2024/National/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2024", "fars", "fatality", "fatalities", "nhtsa", "acc", "adaptive", "cruise", "control", "national", "fatality", "analysis", "reporting", "highway", "traffic", "safety", "administration", "bts"]
    },
    {
        "name": "bts_commute_2016_to_2020_acs_to_work_table_1",
        "description": "BTS American Community Survey (ACS): Commute to Work Table 1, United States and Puerto Rico (2016–2020)",
        "source_url": "https://www.census.gov/topics/employment/commuting/data/tables.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["2016", "2020", "2016-2020", "acs", "american", "community", "service", "commute", "bts", "us", "united", "states", "u.s.", "Puerto Rico", "table 1", "1st table", "first"])
    },
    {
        "name": "bts_phmsa_mile_and_facility_data_ungs_2025",
        "description": "BTS Pipeline and Hazardous Materials Safety Administration (PHMSA): Underground Natural Gas Storage (UNGS) Data (2025)",
        "source_url": "https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["bts", "2025", "underground", "natural", "gas", "ungs", "gas", "phmsa", "pipeline", "and", "hazardous", "materials", "safety", "administration"]
    },
    {
        "name": "bts_afdc_us_ev_stations_2026",
        "description": "BTS Alternative Fuels Data Center (AFDC): Electric Vehicle Charging Stations, United States (2026)",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["bts", "2026", "us", "u.s.", "united", "states", "ev", "electric", "electrical", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_hydrogen_vehicle_stations_2026",
        "description": "BTS Alternative Fuels Data Center (AFDC): Hydrogen Vehicle Fueling Stations, United States (2026)",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["bts", "2026", "us", "u.s.", "united", "states", "hydrogen", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_propane_vehicle_stations_2026",
        "description": "BTS Alternative Fuels Data Center (AFDC): Propane Vehicle Fueling Stations, United States (2026)",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["bts", "2026", "us", "u.s.", "united", "states", "propane", "liquefied", "petroleum", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_cng_vehicle_stations_2026",
        "description": "BTS Alternative Fuels Data Center (AFDC): Compressed Natural Gas (CNG) Vehicle Fueling Stations, United States (2026)",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["bts", "2026", "us", "u.s.", "united", "states", "cng", "compressed", "natural", "gas", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_lng_vehicle_stations_2026",
        "description": "BTS Alternative Fuels Data Center (AFDC): Liquefied Natural Gas (LNG) Vehicle Fueling Stations, United States (2026)",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "us", "u.s.", "united", "states", "lng", "liquefied", "natural", "gas", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_tsi_2000_to_2026",
        "description": "BTS Transportation Services Index (TSI): Freight and Passenger Transportation Volume (2000–2026)",
        "source_url": "https://data.bts.gov/Research-and-Statistics/Transportation-Services-Index-and-Seasonally-Adjus/bw6n-ddqk/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2000", "2026", "bts", "tsi", "freight", "passenger", "volume", "transportation", "services", "index"])
    },
    {
        "name": "bts_nhtsa_fars_api_list_2014_to_2015",
        "description": "BTS National Highway Traffic Safety Administration (NHTSA) Fatality Analysis Reporting System (FARS): API Crash List Data (2014–2015)",
        "source_url": "https://crashviewer.nhtsa.dot.gov/crashviewer/crashapi",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["bts", "2014", "2015", "2014-2015", "api", "fars", "nhtsa", "national", "fatality", "fatalities", "analysis", "reporting", "highway", "traffic", "safety", "administration", "crash", "list"]
    },
    {
        "name": "bts_commute_2011_to_2015_acs_to_work_table_1",
        "description": "BTS American Community Survey (ACS): Commute to Work Table 1, United States and Puerto Rico (2011–2015)",
        "source_url": "https://www.census.gov/topics/employment/commuting/guidance/flows.html",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["2011", "2015", "2011-2015", "american", "community", "survey", "acs", "commute", "u.s.", "puerto", "rico", "table", "1", "1st", "first", "united", "states"])
    },
    {
        "name": "bts_fta_fred_public_transit_ridership_unlinked_passenger_trips_2000_to_2026",
        "description": "BTS FRED FTA Federal Reserve Economic Data: Public Transit Unlinked Passenger Trips and Ridership (2000–2026)",
        "source_url": "https://fred.stlouisfed.org/series/TRANSIT",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["bts", "2000", "2026", "fred", "fta", "federal", "reserve", "economic", "data", "unlinked", "passenger", "trips", "public", "transit", "ridership"])
    },
    {
        "name": "bts_freight_indicators_supply_chain_trucking_rail_monthly_2017_to_2026",
        "description": "BTS Freight Indicators: Supply Chain Trucking and Rail Activity (Monthly, 2017–2026)",
        "source_url": "https://data.bts.gov/Research-and-Statistics/Supply-Chain-and-Freight-Indicators/y5ut-ibwt/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["bts", "freight", "indicator", "supply", "chain", "trucking", "rail", "activity", "monthly", "2017", "2026"])
    },
    {
        "name": "faa_data_gov_ntad_aviation_facilities_2026",
        "description": "National Transportation Atlas Database (NTAD): FAA Aviation Facilities Data (2026)",
        "source_url": "https://catalog.data.gov/dataset/aviation-facilities?from_hint=eyJxIjoiRkFBIE5hdGlvbmFsIiwic29ydCI6InJlbGV2YW5jZSJ9",
        "refresh_cadence": "mixed",
        "license": "Public domain",
        "keywords": ["gov", "ntad", "faa", "aviation", "facilities", "national", "transportation", "atlas", "database", "2026"]
    },
    {
        "name": "faa_dfw_airport_dallas_passenger_stats_may_2026_monthly",
        "description": "FAA Dallas Fort Worth International Airport (DFW): Passenger Data (May 2026)",
        "source_url": "https://www.dfwairport.com/business/about/stats/",
        "refresh_cadence": "mixed",
        "license": "Public domain",
        "keywords": ["faa", "dfw", "dallas", "fort", "worth", "international", "airport", "passenger", "may", "2026"]
    },
    {
        "name": "faa_airport_capacity_profiles_static_2014",
        "description": "FAA Airport Capacity Profiles: National Static Data (July 2014)",
        "source_url": "https://www.faa.gov/airports/planning_capacity/profiles",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["faa", "airport", "capacity", "profiles", "national", "static", "july", "2014"]
    },
    {
        "name": "fra_stb_rail_service_carrier_data_weekly_2017_2026",
        "description": "FRA Surface Transportation Board (STB): Weekly Class I Rail Carrier Service Data (2017–2026)",
        "source_url": "https://www.stb.gov/reports-data/rail-service-data/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": expand_years(["fra", "federal", "railroad", "administration", "stb", "surface", "transportation", "board", "rail", "service", "carrier", "weekly", "national", "class", "1", "i", "roads", "2017", "2026"])
    },
    {
        "name": "fra_rail_equipment_accident_incident_form_54_data",
        "description": "FRA Railroad Equipment Accident and Incident Data (Form 54)",
        "source_url": "https://data.transportation.gov/Railroads/Rail-Equipment-Accident-Incident-Data-Form-54-/85tf-25kj/data_preview",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "rail", "equipment", "accident", "incident", "form", "54"]
    },
    {
        "name": "fry_ferry_golden_gate_ferry_schedule_to_from_san_francisco",
        "description": "FRY Golden Gate Ferry schedules, San Francisco ferry routes, Sausalito ferry, Larkspur ferry, Tiburon ferry, Angel Island ferry, Bay Area ferry transportation",
        "source_url": "https://www.goldengate.org/ferry/route-schedule/sausalito-san-francisco/?backurl=%2Fferry%2Fschedules-maps%2F",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fry", "ferry", "golden", "gate", "schedule", "sausalito", "san francisco", "angel", "island", "larkspur", "tiburon"]
    },
    {
        "name": "fry_mbta_charleston_ferry_weekday_schedule",
        "description": "MBTA ferry schedules, Massachusetts Bay Transportation Authority, Boston Harbor ferry, Charlestown ferry, Long Wharf ferry, weekday ferry service, ferry transportation",
        "source_url": "https://www.mbta.com/schedules/Boat-F4/timetable",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fry", "mbta", "massachusetts", "bay", "transportation", "authority", "ferry", "charleston", "schedule", "weekday", "long", "wharf"]
    },
    {
        "name": "fry_steamship_schedule_june_to_sept_woods_hole_to_marthas_vineyard",
        "description": "FRY Travel between Woods Hole and Martha's Vineyard, Steamship Authority ferry schedules, Woods Hole ferry, Martha's Vineyard ferry, ferry service, June–September 2026",
        "source_url": "https://www.steamshipauthority.com/schedules",
        "refresh_cadence": "seasonal",
        "license": "Public domain",
        "keywords": expand_months(["fry", "steamship", "authority", "woods", "hole", "martha's", "vineyard", "ferry", "schedule", "june", "september", "2026"])
    },
    { 
        "name": "fry_bts_ncfo_operator_us_2024",
        "description": "BTS National Census of Ferry Operators (NCFO), U.S. ferry operators, United States ferry services, ferry census data, 2024",
        "source_url": "https://www.bts.gov/NCFO",
        "refresh_cadence": "biennial",
        "license": "Public domain",
        "keywords": ["fry", "bts", "ncfo", "national", "census", "ferry", "operator", "us", "u.s.", "united", "states", "2024"]
    },
    {
        "name": "fry_marad_vessel_us_flagged_fleet_list_january_2026",
        "description": "MARAD U.S.-flag vessel fleet, U.S. Maritime Administration, United States flagged vessels, vessel fleet list, maritime transportation, January 2026",
        "source_url": "https://www.maritime.dot.gov/data-reports/us-flag-fleet-CY-2026",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["fry", "marad", "us", "u.s.", "united", "states", "maritime", "administration", "vessel", "fleet", "flagged", "january", "list", "2026"]
    },
    {
        "name": "fry_usace_wcsc_wtlus_consolidated_report_2023",
        "description": "FRY USACE Waterborne Transportation Lines of the United States (WTLUS) 2023 consolidated report, vessel data, vessel companies, vessel characteristics, U.S. waterborne transportation statistics",
        "source_url": "https://www.iwr.usace.army.mil/About/Technical-Centers/WCSC-Waterborne-Commerce-Statistics-Center/WCSC-Vessel-Characteristics/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["fry", "usace", "wtlus", "waterborne", "transportation", "lines", "united", "states", "army", "corps", "engineers", "vessel", "data", "companies", "characteristics", "maritime", "commerce", "statistics", "report", "2023"]
    },
    { # Start here
        "name": "fry_bts_transit_safety_incidents_us_1990_to_2024",
        "description": "FRY BTS National transit safety mode incidents reported, U.S. (1990–2024)",
        "source_url": "https://www.bts.gov/content/transit-safety-data-modea-all-reported-incidentsb",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["fry", "bts", "transit", "safety", "mode", "us", "u.s.", "united", "states", "incidents", "reported", "1990", "2024", "national"])
    },
    { # runtime problems
        "name": "faa_kaggle_us_dot_2015_flight_delays_cancellations",
        "description": "Kaggle U.S. national flights: departure times and delays (2015)",
        "source_url": "https://www.kaggle.com/datasets/usdot/flight-delays/data",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["national", "us", "u.s.", "united", "states", "faa", "2015", "flights", "kaggle", "time", "departure", "delays", "dot", "department", "transportation", "airport", "origin", "tail", "number", "cancellations"]
    },
    { # Start here
        "name": "faa_kaggle_2019_to_2023_flights_delays_cancellations",
        "description": "Kaggle: 2015 U.S. flights with departure time, delays, and cancellations",
        "source_url": "https://www.kaggle.com/datasets/patrickzel/flight-delay-and-cancellation-dataset-2019-2023?select=flights_sample_3m.csv",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": expand_years(["national", "us", "u.s.", "united", "states", "faa", "2019", "2023", "flights", "kaggle", "time", "departure", "delays", "airport", "origin", "tail", "number", "cancellations"])
    },
    {
        "name": "faa_kaggle_2019_flights_delays_weather",
        "description": "Kaggle FAA flights: departure time and weather delays (2019)",
        "source_url": "https://www.kaggle.com/datasets/threnjen/2019-airline-delays-and-cancellations",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["faa", "2019", "flights", "kaggle", "time", "departure", "delays", "airport", "carrier", "name", "weather"]
    },
    {
        "name": "faa_panynj_airport_jfk_lga_ewr_traffic_data",
        "description": "FAA PANYNJ airport traffic: JFK, LGA, EWR, SWF (2000–2026)",
        "source_url": "https://www.panynj.gov/airports/en/statistics-general-info.html",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["faa", "panynj", "2000", "2026", "airport", "traffic", "jfk", "lga", "ewr", "swfs", "port", "authority", "new", "york", "jersey"])
    },
    { # Problem entry
        "name": "fta_cost_database_sept_2024",
        "description": "FTA Transit Resource Network (TRN) transit cost database (September 2024)",
        "source_url": "https://www.transit.dot.gov/capital-cost-database",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["trn", "transit", "2024", "fta", "cost", "database", "september", "sept", "resource", "network"]
    },
    {
        "name": "fra_gtfs_static_schedule_trips",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Trips data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "trips"]
    },
    {
        "name": "fra_gtfs_static_schedule_routes",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Routes data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "routes"]
    },
    {
        "name": "fra_gtfs_static_schedule_shapes",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Shapes data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "shapes"]
    },
    {
        "name": "fra_gtfs_static_schedule_stops",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Stops data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "stops"]
    },
    {
        "name": "fra_gtfs_static_schedule_stop_times",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Stop Times data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "stop", "times"]
    },
    {
        "name": "fra_gtfs_static_schedule_fare_rules",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Fare Rules data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "fare", "rules"]
    },
    {
        "name": "fra_gtfs_static_schedule_fare_attributes",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Fare Attributes data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "fare", "attributes"]
    },
    {
        "name": "fra_gtfs_static_schedule_calendar_dates",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Calendar Dates data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "calendar", "dates"]
    },
    {
        "name": "fra_gtfs_static_schedule_calendar",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Calendar data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "calendar"]
    },
    {
        "name": "fra_gtfs_static_schedule_agency",
        "description": "FRA General Transit Feed Specification (GTFS) Static Schedule Agency data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "federal", "railroad", "administration", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "agency"]
    },
    {
        "name": "bts_amtrak_otp_trends_delay_causes_annual_report",
        "description": "BTS Amtrak On-Time Performance Trends and Hours of Delay by Cause (1980–2024)",
        "source_url": "https://www.bts.gov/content/amtrak-time-performance-trends-and-hours-delay-cause",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["1980", "2024", "1980-2024", "fra", "bts", "on", "time", "performance", "amtrak", "national", "trends", "delay", "otp", "annual", "report", "cause"])
    },
    {
        "name": "fra_enforcement_annual_report_2021",
        "description": "Federal Railroad Administration: Fiscal Year 2021 Enforcement Report",
        "source_url": "https://railroads.dot.gov/sites/fra.dot.gov/files/2022-05/FY21%20Annual%20Enforcement%20Report.pdf",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2021", "federal", "railroad", "administration", "fra", "enforcement", "safety", "civil", "penalties", "national", "annual", "report"]
    },
    {
        "name": "fra_state_rail_plans_2016_alaska",
        "description": "Federal Railroad Administration: Alaska Fiscal Year 2021 Enforcement Report",
        "source_url": "https://railroads.dot.gov/rail-network-development/planning/systems-planning/inventory-state-rail-plans",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["2016", "federal", "railroad", "administration", "fra", "state", "rail", "plan", "national", "alaska"]
    },
    {
        "name": "fra_state_rail_plans_2014_alabama",
        "description": "Federal Railroad Administration: Alabama Rail Plan Summary (2014)",
        "source_url": "https://railroads.dot.gov/rail-network-development/planning/systems-planning/inventory-state-rail-plans",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["2014", "federal", "railroad", "administration", "fra", "state", "rail", "plan", "national", "alabama"]
    },
    {
        "name": "fra_state_rail_plans_2017_dc",
        "description": "FRA 2017 state rail plan: District of Columbia",
        "source_url": "https://railroads.dot.gov/rail-network-development/planning/systems-planning/inventory-state-rail-plans",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["2017", "federal", "railroad", "administration", "fra", "state", "rail", "plan", "national", "dc", "district", "columbia"]
    },
    {
        "name": "fra_hrgc_incidents_inventory_trespasser_summary_2021_to_2026",
        "description": "Federal Railroad Administration: HRGC Inventory and Trespasser High-Level Summary (2021-2026)",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2021", "2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "trespasser", "inventory", "high-level", "summary"])
    },
    {
        "name": "fra_hrgc_incidents_fatalities_injuries_2022_to_2026",
        "description": "Federal Railroad Administration: HRGC Incidents, Fatalities and Injuries (2022-2026)",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2022", "2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "fatalities", "injuries"])
    },
    {
        "name": "fra_hrgc_incidents_map_2026",
        "description": "Federal Railroad Administration: HRGC Incidents Map (2026)",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "map"]
    },
    {
        "name": "fra_hrgc_incidents_detail_listing_2026",
        "description": "Federal Railroad Administration: Incidents Listing (2026)",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "listing", "list", "detail", "detailed"]
    },
    {
        "name": "fra_hrgc_state_incidents_summary_2022_to_2026",
        "description": "Federal Railroad Administration: Incidents by States Summary (2022-2026)",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2022", "2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "state", "incidents", "summary"])
    },
    {
        "name": "fra_aar_rcaf_q3_submission_2026",
        "description": "Federal Railroad Administration: Association American Railroads (AAR) Rail Cost Adjustment Factor Q3 Submission (2026)",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q3", "quarter", "3", "submission"]
    },
    {
        "name": "fra_aar_rcaf_q2_submission_2026",
        "description": "Federal Railroad Administration: Association American Railroads (AAR) Rail Cost Adjustment Factor Q2 Submission (2026)",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q2", "quarter", "2", "submission"]
    },
    {
        "name": "fra_aar_rcaf_q1_submission_2026",
        "description": "Federal Railroad Administration: Association American Railroads (AAR) Rail Cost Adjustment Factor Q1 Submission (2026)",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q1", "quarter", "1", "submission"]
    },
    {
        "name": "fra_aar_rcaf_q3_decision_2026",
        "description": "Federal Railroad Administration: Association American Railroads (AAR) Rail Cost Adjustment Factor Q3 Decision (2026)",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q3", "quarter", "3", "decision"]
    },
    {
        "name": "fra_aar_rcaf_q2_decision_2026",
        "description": "Federal Railroad Administration: Association American Railroads (AAR) Rail Cost Adjustment Factor Q2 Decision (2026)",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q2", "quarter", "2", "decision"]
    },
    {
        "name": "fra_aar_rcaf_q1_decision_2026",
        "description": "Federal Railroad Administration: Association American Railroads (AAR) Rail Cost Adjustment Factor Q1 Decision (2026)",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q1", "quarter", "1", "decision"]
    },
    {
        "name": "bts_faa_14_cfr_part_145_av_repair_stations",
        "description": "FAA 14 CFR Part 145 aviation repair station certification, facilities, maintenance, and operational requirements information",
        "source_url": "https://www.faa.gov/data_research/aviation_data_statistics/data_downloads",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "faa", "14", "code", "federal", "regulations", "cfr", "aviation", "av", "facilities", "part", "145", "repair", "station", "operational", "requirements"]
    },
    {
        "name": "bts_faa_14_cfr_part_147_av_mechanical_schools",
        "description": "FAA 14 CFR Part 147 aviation maintenance schools and facilities providing information on approved mechanical training programs, school locations, and aviation maintenance education requirements",
        "source_url": "https://www.faa.gov/data_research/aviation_data_statistics/data_downloads",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "faa", "14", "code", "federal", "regulations", "cfr", "aviation", "av", "facilities", "part", "147", "mechanical", "school", "operational", "requirements", "education"]
    },
    {
        "name": "bts_faa_14_cfr_part_141_av_pilot_schools",
        "description": "FAA 14 CFR Part 141 pilot schools and facilities providing information on approved flight programs, certifications, locations, contacts, and operational education requirements",
        "source_url": "https://www.faa.gov/data_research/aviation_data_statistics/data_downloads",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "faa", "14", "code", "federal", "regulations", "cfr", "aviation", "av", "facilities", "part", "141", "pilot", "school", "operational", "requirements", "education"]
    },
    {
        "name": "bts_faa_14_cfr_part_142_av_training_centers",
        "description": "FAA 14 CFR Part 142 aviation training centers and facilities providing information on approved training programs, certifications, locations, contacts, and operational education requirements",
        "source_url": "https://www.faa.gov/data_research/aviation_data_statistics/data_downloads",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2026", "faa", "14", "code", "federal", "regulations", "cfr", "aviation", "av", "facilities", "part", "142", "training", "center", "operational", "requirements", "education"]
    },
    {
        "name": "fta_analysis_capital_cost_database_report_june_2025",
        "description": "Federal Transit Administration (FTA): Analysis of Capital Cost Database report (June 2025)",
        "source_url": "https://enotrans.org/eno-resources/analysis-of-the-federal-transit-administrations-capital-cost-database/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["june", "2025", "fta", "federal", "transit", "administration", "analysis", "capital", "cost", "database", "report"]
    },
    {
        "name": "faa_massport_boston_logan_international_airport_report_may_2026",
        "description": "FAA Massachusetts Port Authority (MASSPORT): Boston Logan International Airport Statistics (May 2026)",
        "source_url": "https://www.massport.com/logan-airport/about-logan/airport-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["may", "2026", "faa", "massport", "massachusetts", "port", "authority", "boston", "logan", "international", "airport", "statistics"]
    },
    {
        "name": "bts_us_waterborne_foreign_trade_customs_port_2000_to_2017",
        "description": "BTS U.S. Waterborne Foreign Trade by U.S. Customs Port (2000-2017)",
        "source_url": "https://www.maritime.dot.gov/data-reports/data-statistics/data-statistics",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": expand_years(["2000", "2017", "bts", "waterborne", "foreign", "trade", "customs", "united", "states", "us", "u.s.", "port"])
    },
    {
        "name": "bts_enplanements_all_commercial_service_airport_rank_2023",
        "description": "BTS CY 2023 Passenger Boarding: Enplanements at All Commercial Service Airports (by Rank)",
        "source_url": "https://www.faa.gov/airports/planning_capacity/passenger_allcargo_stats/passenger/previous_years",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2023", "cy", "bts", "enplanements", "all", "commercial", "rank", "service", "passenger", "boarding", "airport", "airports"]
    },
    {
        "name": "bts_enplanements_all_commercial_service_airport_primary_general_aviation_2023",
        "description": "BTS CY 2023 Passenger Boarding: Enplanements at All Commercial Service Airports (Primary, Non-primary Commercial Service, and General Aviation)",
        "source_url": "https://www.faa.gov/airports/planning_capacity/passenger_allcargo_stats/passenger/previous_years",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2023", "cy", "bts", "enplanements", "all", "commercial", "primary", "non", "general", "aviation", "service", "passenger", "boarding", "airport", "airports"]
    },
    {
        "name": "bts_airport_qualifying_cargo_rank_order_percent_change_2023",
        "description": "BTS CY 2023 All-Cargo Airports by Landed Weight: Qualifying Cargo Airports, Rank Order, and Percent Change from 2022",
        "source_url": "https://www.faa.gov/airports/planning_capacity/passenger_allcargo_stats/passenger/previous_years",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2023", "cy", "bts", "qualifying", "landed", "weight", "all", "cargo", "rank", "order", "percent", "change", "2022", "service", "passenger", "boarding", "airport", "airports"]
    },
    {
        "name": "bts_fhwa_performance_measures_congestion_reliability_june_2018",
        "description": "BTS Federal Highway Administration (FHA): National Performance Measures for Congestion, Reliability, and Freight, and CMAQ Traffic Congestion (June 2018)",
        "source_url": "https://www.fhwa.dot.gov/tpm/guidance/hif18040.pdf",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2018", "june", "bts", "qualifying", "fha", "federal", "highway", "administration", "national", "performance", "measures", "congestion", "reliability", "frieght", "cmaq", "traffic"]
    },
    {
        "name": "bts_nts_us_energy_intensity_certificated_air_carriers_all_services",
        "description": "BTS National Transportation Statistics(NTS) U.S. Energy Intensity of Certificated Air Carriers, All Services data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1960", "2025", "bts", "national", "transportation", "energy", "nts", "intensity", "air", "carriers", "all", "services" "us", "u.s.", "united", "states"])
    
    },
    {
        "name": "bts_nts_us_energy_intensity_amtrak_services",
        "description": "BTS National Transportation Statistics(NTS) U.S. Energy Intensity of of Amtrak Services data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1975", "2025", "bts", "national", "transportation", "energy", "nts", "intensity", "amtrak", "services" "us", "u.s.", "united", "states"])
        
    },
    {
        "name": "bts_nts_us_bus_occupant_safety",
        "description": "BTS National Transportation Statistics(NTS) U.S. Bus Occupant Safety data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1975", "2025", "bts", "national", "transportation", "nts", "bus", "occupant", "safety" "us", "u.s.", "united", "states"])
            
    },
    {
        "name": "bts_nts_us_truck_occupant_safety",
        "description": "BTS National Transportation Statistics(NTS) U.S. Truck Occupant Safety data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1975", "2025", "bts", "national", "transportation", "nts", "truck", "occupant", "safety" "us", "u.s.", "united", "states"])
                
    },
    {
        "name": "fra_us_railroad_exam_employee_recruitment_retention",
        "description": "FRA U.S. Examination of Employee Recruitment and Retention in the U.S. Railroad Industry data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "quarterly",
        "license": "Public domain", # All files are public
        "keywords": ["2007", "fra", "federal", "railroad", "administration", "examination", "employee", "recruitment", "retention", "us", "u.s.", "united", "states", "industry"]
                    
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
