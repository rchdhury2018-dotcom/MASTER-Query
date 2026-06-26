import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
 
@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE, description TEXT,
                source_url TEXT, refresh_cadence TEXT,
                license TEXT, keywords TEXT
            )"""))
        conn.execute(text("""
            CREATE TABLE files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id INTEGER, s3_key TEXT, s3_bucket TEXT,
                size_bytes INTEGER, file_date TEXT
            )"""))
        conn.execute(text("""
            CREATE TABLE request_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                raw_query TEXT, parsed_dataset TEXT, parsed_date TEXT,
                file_id INTEGER, status TEXT, response_time_ms INTEGER
            )"""))
    return sessionmaker(bind=engine)()
