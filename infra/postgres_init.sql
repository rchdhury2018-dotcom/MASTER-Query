-- Datasets: one row per logical dataset (OPSNET, BTS On-Time, etc.)
CREATE TABLE IF NOT EXISTS datasets (
    id              SERIAL PRIMARY KEY,
    name            TEXT NOT NULL UNIQUE,
    description     TEXT,
    source_url      TEXT,
    refresh_cadence TEXT,
    license         TEXT,
    keywords        TEXT[],
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
 
-- Files: one row per physical file in S3
CREATE TABLE IF NOT EXISTS files (
    id             SERIAL PRIMARY KEY,
    dataset_id     INTEGER REFERENCES datasets(id) ON DELETE CASCADE,
    s3_key         TEXT NOT NULL,
    s3_bucket      TEXT NOT NULL,
    size_bytes     BIGINT,
    file_date      DATE,
    uploaded_at    TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (s3_bucket, s3_key)
);
 
-- Request cache: tracks recent retrievals + status
CREATE TABLE IF NOT EXISTS request_cache (
    id                SERIAL PRIMARY KEY,
    raw_query         TEXT,
    parsed_dataset    TEXT,
    parsed_date       DATE,
    file_id           INTEGER REFERENCES files(id) ON DELETE SET NULL,
    status            TEXT NOT NULL,            -- "hit", "miss", "error"
    response_time_ms  INTEGER,
    requested_at      TIMESTAMPTZ DEFAULT NOW()
);

-- File Feedback Cache: Tracks user feedback based on whether they give feedback or not
CREATE TABLE IF NOT EXISTS file_feedback_cache (
    feedback_id SERIAL PRIMARY KEY, 
    request_cache_id INTEGER, 
    feedback TEXT
);


 
CREATE INDEX idx_files_dataset_date ON files (dataset_id, file_date);
CREATE INDEX idx_request_cache_time ON request_cache (requested_at);
