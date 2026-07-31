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
        "keywords": expand_years(["1960", "2025", "bts", "national", "transportation", "mileage", "nts", "statistics", "pipeline", "gas", "oil", "us", "u.s.", "united", "states"])

    },
    {
        "name": "bts_nts_us_air_carrier_ga_fleet_1965_to_2025",
        "description": "NTS Air Carrier and General Aviation Fleet 1960 to 2025 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1965", "2025", "bts", "national", "us", "u.s.", "united", "states", "nts", "transportation", "statistics", "air", "carrier", "general", "aviation", "fleet"])

    },
    {
        "name": "bts_nts_highway_noise_barrier_construction_1963_to_2025",
        "description": "NTS Highway Noise Barrier Construction 1963 to 2025 data",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1963", "2025", "us", "u.s.", "united", "states", "bts", "national", "highway", "nts", "transportation", "statistics", "noise", "barrier", "construction"])

    },
    {
        "name": "bts_nts_us_co2_energy_sector_1975_to_2025",
        "description": "NTS U.S. Carbon Dioxide Emissions from Energy Use by Sector",
        "source_url": "https://www.bts.gov/topics/national-transportation-statistics",
        "refresh_cadence": "monthly",
        "license": "Public domain", # All files are public
        "keywords": expand_years(["1975", "2025", "us", "u.s.", "united", "states", "bts", "national", "carbon", "nts", "transportation", "statistics", "dioxide", "co2", "energy", "emissions", "sector"])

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
        "keywords": expand_years(["2016", "2020", "2016-2020", "acs", "commute", "us", "united", "states", "u.s.", "Puerto Rico", "table 1", "1st table", "first"])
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
        "name": "bts_afdc_us_ev_stations_2026",
        "description": "BTS AFDC Electric Vehicle US data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "us", "u.s.", "united", "states", "ev", "electric", "electrical", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_hydrogen_vehicle_stations_2026",
        "description": "BTS AFDC Hydrogen Vehicle US data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "us", "u.s.", "united", "states", "hydrogen", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_propane_vehicle_stations_2026",
        "description": "BTS AFDC Propane Vehicle station US data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "us", "u.s.", "united", "states", "propane", "liquefied", "petroleum", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_cng_vehicle_stations_2026",
        "description": "BTS AFDC CNG Vehicle station US data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "us", "u.s.", "united", "states", "cng", "compressed", "natural", "gas", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
    },
    {
        "name": "bts_afdc_us_lng_vehicle_stations_2026",
        "description": "BTS AFDC LNG Vehicle station US data",
        "source_url": "https://afdc.energy.gov/corridors",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "us", "u.s.", "united", "states", "lng", "liquefied", "natural", "gas", "vehicle", "afdc", "alternative", "fuel", "stations", "station"]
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
        "name": "faa_dfw_airport_dallas_passenger_stats_may_2026_monthly",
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
        "name": "fry_ferry_golden_gate_ferry_schedule_to_from_san_francisco",
        "description": "FRY Ferry Golden Gate schedule document",
        "source_url": "https://www.goldengate.org/ferry/route-schedule/sausalito-san-francisco/?backurl=%2Fferry%2Fschedules-maps%2F",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fry", "ferry", "golden", "gate", "schedule", "sausalito", "san francisco", "angel", "island", "larkspur", "tiburon"]
    },
    {
        "name": "fry_mbta_charleston_ferry_weekday_schedule",
        "description": "MBTA Charleston Ferry Schedule document",
        "source_url": "https://www.mbta.com/schedules/Boat-F4/timetable",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["fry", "mbta", "massachusetts", "bay", "transportation", "authority", "ferry", "charleston", "schedule", "weekday", "long", "wharf"]
    },
    {
        "name": "fry_steamship_schedule_june_to_sept_woods_hole_to_marthas_vineyard",
        "description": "Ferry Steamship Authority Martha's Vineyard Ferry Schedule from June to September",
        "source_url": "https://www.steamshipauthority.com/schedules",
        "refresh_cadence": "seasonal",
        "license": "Public domain",
        "keywords": expand_months(["fry", "steamship", "authority", "woods", "hole", "martha's", "vineyard", "ferry", "schedule", "june", "september", "2026"])
    },
    {
        "name": "fry_bts_ncfo_operator_us_national_2024",
        "description": "Ferry BTS NCFO U.S. National 2024 Operator data",
        "source_url": "https://www.bts.gov/NCFO",
        "refresh_cadence": "biennial",
        "license": "Public domain",
        "keywords": ["fry", "bts", "ncfo", "national", "census", "ferry", "operators", "us", "u.s.", "united", "states", "2024"]
    },
    {
        "name": "fry_marad_vessel_us_flagged_fleet_list_january_2026",
        "description": "Ferry MARAD U.S. Flagged Fleet January 2026 data",
        "source_url": "https://www.maritime.dot.gov/data-reports/us-flag-fleet-CY-2026",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["fry", "marad", "us", "u.s.", "united", "states", "maritime", "administration", "vessel", "fleet", "flagged", "january", "list", "2026"]
    },
    {
        "name": "fry_usace_wcsc_wtlus_consolidated_report_2023",
        "description": "Ferry USACE WCSC WTLUS Vessel Consolidated 2023 Report",
        "source_url": "https://www.iwr.usace.army.mil/About/Technical-Centers/WCSC-Waterborne-Commerce-Statistics-Center/WCSC-Vessel-Characteristics/",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["fry", "usace", "wcsc", "wtlus", "us", "u.s.", "united", "states", "army", "corps", "engineers", "waterborne", "commerce", "statistics", "center", "vessel", "transportation", "lines", "consolidated", "report", "2023"]
    },
    {
        "name": "fry_bts_transit_safety_incidents_us_national",
        "description": "Ferry BTS Transit Safety data by Mode for all Reported Incidents",
        "source_url": "https://www.bts.gov/content/transit-safety-data-modea-all-reported-incidentsb",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["fry", "bts", "transit", "safety", "mode", "us", "u.s.", "united", "states", "incidents", "reported", "1990", "2024"]
    },
    {
        "name": "faa_kaggle_us_dot_2015_flight_delays_cancellations",
        "description": "Kaggle US DOT 2015 Flight delays and Cancellations",
        "source_url": "https://www.kaggle.com/datasets/usdot/flight-delays/data",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["national", "us", "u.s.", "united", "states", "faa", "2015", "flights", "kaggle", "time", "departure", "delays", "dot", "department", "transportation", "airport", "origin", "tail", "number", "cancellations"]
    },
    {
        "name": "faa_kaggle_national_2019_to_2023_flights_delays_cancellations",
        "description": "Kaggle US 2019 to 2023 Flight delays and Cancellations",
        "source_url": "https://www.kaggle.com/datasets/patrickzel/flight-delay-and-cancellation-dataset-2019-2023?select=flights_sample_3m.csv",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": expand_years(["national", "us", "u.s.", "united", "states", "faa", "2019", "2023", "flights", "kaggle", "time", "departure", "delays", "airport", "origin", "tail", "number", "cancellations"])
    },
    {
        "name": "faa_kaggle_2019_flights_delays_weather",
        "description": "Kaggle 2019 Flight delays w/Weather",
        "source_url": "https://www.kaggle.com/datasets/threnjen/2019-airline-delays-and-cancellations",
        "refresh_cadence": "static",
        "license": "Public domain",
        "keywords": ["faa", "2019", "flights", "kaggle", "time", "departure", "delays", "airport", "carrier", "name", "weather"]
    },
    {
        "name": "faa_panynj_airport_jfk_lga_ewr_traffic_data",
        "description": "FAA PANYNJ Airport Traffic Data",
        "source_url": "https://www.panynj.gov/airports/en/statistics-general-info.html",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["faa", "panynj", "2000", "2026", "airport", "traffic", "jfk", "lga", "ewr", "port", "authority", "new", "york", "jersey"])
    },
    {
        "name": "trn_fta_cost_database_sept_2024",
        "description": "FTA Cost Database September 2024 data",
        "source_url": "https://www.transit.dot.gov/capital-cost-database",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["trn", "transit", "2024", "fta", "cost", "database", "september", "sept"]
    },
    {
        "name": "fra_gtfs_static_schedule_trips",
        "description": "FRA GTFs Static Schedule Trips data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "trips"]
    },
    {
        "name": "fra_gtfs_static_schedule_routes",
        "description": "FRA GTFs Static Schedule Routes data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "routes"]
    },
    {
        "name": "fra_gtfs_static_schedule_shapes",
        "description": "FRA GTFs Static Schedule Shapes data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "shapes"]
    },
    {
        "name": "fra_gtfs_static_schedule_stops",
        "description": "FRA GTFs Static Schedule Stops data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "stops"]
    },
    {
        "name": "fra_gtfs_static_schedule_stop_times",
        "description": "FRA GTFs Static Schedule Stop Times data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "stop", "times"]
    },
    {
        "name": "fra_gtfs_static_schedule_fare_rules",
        "description": "FRA GTFs Static Schedule Fare Rules data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "fare", "rules"]
    },
    {
        "name": "fra_gtfs_static_schedule_fare_attributes",
        "description": "FRA GTFs Static Schedule Fare Attributes data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "fare", "attributes"]
    },
    {
        "name": "fra_gtfs_static_schedule_calendar_dates",
        "description": "FRA GTFs Static Schedule Calendar Dates data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "calendar", "dates"]
    },
    {
        "name": "fra_gtfs_static_schedule_calendar",
        "description": "FRA GTFs Static Schedule Calendar data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "calendar"]
    },
    {
        "name": "fra_gtfs_static_schedule_agency",
        "description": "FRA GTFs Static Schedule Agency data",
        "source_url": "https://metra.com/developers",
        "refresh_cadence": "real-time",
        "license": "Public domain",
        "keywords": ["fra", "gtfs", "general", "transit", "feed", "specification", "static", "schedule", "agency"]
    },
    {
        "name": "bts_amtrak_otp_trends_delay_causes_national_annual_report",
        "description": "BTS Amtrak On-Time Performance Trends and Hours of Delay by Cause report",
        "source_url": "https://www.bts.gov/content/amtrak-time-performance-trends-and-hours-delay-cause",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": expand_years(["1980", "2024", "fra", "bts", "on-time", "performance", "amtrak", "national", "trends", "delay", "otp", "annual", "report"])
    },
    {
        "name": "fra_enforcement_annual_report_national_2021",
        "description": "Federal Railroad Administration: Fiscal Year 2021 Enforcement Report",
        "source_url": "https://railroads.dot.gov/sites/fra.dot.gov/files/2022-05/FY21%20Annual%20Enforcement%20Report.pdf",
        "refresh_cadence": "annual",
        "license": "Public domain",
        "keywords": ["2021", "federal", "railroad", "administration", "fra", "enforcement", "safety", "civil", "penalties", "national", "annual", "report"]
    },
    {
        "name": "fra_state_rail_plans_national_2016_alaska",
        "description": "Federal Railroad Administration: Alaska Fiscal Year 2021 Enforcement Report",
        "source_url": "https://railroads.dot.gov/rail-network-development/planning/systems-planning/inventory-state-rail-plans",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["2016", "federal", "railroad", "administration", "fra", "state", "rail", "plan", "national", "alaska"]
    },
    {
        "name": "fra_state_rail_plans_national_2014_alabama",
        "description": "Federal Railroad Administration: Alabama Rail Plan Summary",
        "source_url": "https://railroads.dot.gov/rail-network-development/planning/systems-planning/inventory-state-rail-plans",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["2014", "federal", "railroad", "administration", "fra", "state", "rail", "plan", "national", "alabama"]
    },
    {
        "name": "fra_state_rail_plans_national_2017_dc",
        "description": "Federal Railroad Administration: D.C. STATE RAIL PLAN: FINAL REPORT",
        "source_url": "https://railroads.dot.gov/rail-network-development/planning/systems-planning/inventory-state-rail-plans",
        "refresh_cadence": "quarterly",
        "license": "Public domain",
        "keywords": ["2017", "federal", "railroad", "administration", "fra", "state", "rail", "plan", "national", "dc", "district", "columbia"]
    },
    {
        "name": "fra_hrgc_incidents_inventory_trespasser_summary_2021_to_2026",
        "description": "Federal Railroad Administration: HRGC Inventory and Trespasser High-Level Summary",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2021", "2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "trespasser", "inventory", "high-level", "summary"])
    },
    {
        "name": "fra_hrgc_incidents_fatalities_injuries_2022_to_2026",
        "description": "Federal Railroad Administration: HRGC Incidents, Fatalities and Injuries",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2022", "2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "fatalities", "injuries"])
    },
    {
        "name": "fra_hrgc_incidents_map_2026",
        "description": "Federal Railroad Administration: HRGC Incidents Map",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "map"]
    },
    {
        "name": "fra_hrgc_incidents_detail_listing_2026",
        "description": "Federal Railroad Administration: Incidents Listing",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "incidents", "listing", "list", "detail", "detailed"]
    },
    {
        "name": "fra_hrgc_state_incidents_summary_2022_to_2026",
        "description": "Federal Railroad Administration: Incidents by States Summary",
        "source_url": "https://data.transportation.gov/stories/s/Highway-Rail-Incidents-Inventory-and-Trespasser-Hi/eqb9-f3e5/",
        "refresh_cadence": "monthly",
        "license": "Public domain",
        "keywords": expand_years(["2022", "2026", "federal", "railroad", "administration", "fra", "hrgc", "highway", "rail", "grade", "crossing", "state", "incidents", "summary"])
    },
    {
        "name": "fra_aar_rcaf_q3_submission_2026",
        "description": "Federal Railroad Administration: AAR Rail Cost Adjustment Factor Q3 Submission",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q3", "quarter", "3", "submission"]
    },
    {
        "name": "fra_aar_rcaf_q2_submission_2026",
        "description": "Federal Railroad Administration: AAR Rail Cost Adjustment Factor Q2 Submission",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q2", "quarter", "2", "submission"]
    },
    {
        "name": "fra_aar_rcaf_q1_submission_2026",
        "description": "Federal Railroad Administration: AAR Rail Cost Adjustment Factor Q1 Submission",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q1", "quarter", "1", "submission"]
    },
    {
        "name": "fra_aar_rcaf_q3_decision_2026",
        "description": "Federal Railroad Administration: AAR Rail Cost Adjustment Factor Q3 Decision",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q3", "quarter", "3", "decision"]
    },
    {
        "name": "fra_aar_rcaf_q2_decision_2026",
        "description": "Federal Railroad Administration: AAR Rail Cost Adjustment Factor Q2 Decision",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q2", "quarter", "2", "decision"]
    },
    {
        "name": "fra_aar_rcaf_q1_decision_2026",
        "description": "Federal Railroad Administration: AAR Rail Cost Adjustment Factor Q1 Decision",
        "source_url": "https://www.aar.org/data-center/",
        "refresh_cadence": "near-real-time",
        "license": "Public domain",
        "keywords": ["2026", "federal", "railroad", "administration", "fra", "aar", "association", "american", "railroads", "rcaf", "rail", "cost", "adjustment", "factor", "q1", "quarter", "1", "decision"]
    },
    




]

'''
test_file = open("test.txt", "+r")
test = test_file.read()
count = 0
files_not_written = open("file_not_written.txt", "+a")
for entry in DATASETS:
    name = entry['name']
    count+=1
    if name not in test:
        print(name, count)
        files_not_written.write("\n"+ name)

test_file.close()
files_not_written.close()
'''

import os

directory = r"C:\Users\ryan.chowdhury\data-warehouse\data_seeds"

all_empty = False

for item in os.listdir(directory):
    path = os.path.join(directory, item)
    if os.path.isdir(path) and not os.listdir(path):
        print(f"{item} is empty")

print(all_empty)

'''
Use this to find any missing files in the files table if dataset name doesn't appear
SELECT d.id, d.name
FROM datasets d
WHERE NOT EXISTS (
    SELECT 1 # Basically NULL. Only wants to find matching d.name
    FROM files f
    WHERE f.s3_key ILIKE '%' || d.name || '%'
);
'''