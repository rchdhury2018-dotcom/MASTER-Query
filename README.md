## Overview

The **MASTER Query Toolkit** is a three-tier data retrieval system that enables users to search transportation datasets using natural language.

The application consists of:

* **Frontend:** Tkinter desktop GUI
* **Backend:** FastAPI application written in Python
* **Storage Layer:** PostgreSQL metadata database with MinIO (S3-compatible object storage)

The backend interprets a user's query, locates the appropriate dataset using metadata stored in PostgreSQL, retrieves the file from MinIO (or AWS S3 in production), performs lightweight data cleaning, and returns the result to the desktop application.

***Note: Old Url Repo: https://sainadella1@bitbucket.org/itworksdc/data-warehouse.git***
---

# Architecture

## Overall Flow

```text
+------------+
|  Frontend  |
|  Tkinter   |
+------------+
      |
      | HTTP Request
      v
+-------------------------+
|     FastAPI Backend     |
+-------------------------+
      |
      | Parse Query
      v
+-------------------------+
| parse_query.py          |
+-------------------------+
      |
      | Structured Intent
      v
+-------------------------+
| pattern_recognition.py  |
+-------------------------+
      |
      | PostgreSQL Metadata
      v
+-------------------------+
| datasets / files tables |
+-------------------------+
      |
      | Matching File
      v
+-------------------------+
| clean_data.py           |
+-------------------------+
      |
      | Retrieve Object
      v
+-------------------------+
| MinIO / Amazon S3       |
+-------------------------+
      |
      v
Frontend displays result
```

SQLite is used only during unit testing for fast execution.

---

# Backend Design

Every request executes three modules sequentially.

## 1. `parse_query.py`

Responsible for:

* Parsing natural language queries
* Detecting dates
* Extracting dataset hints
* Tokenizing keywords

### Example

**Input**

```text
Show me OPSNET data for January 15 2024
```

**Output**

```text
dataset_hint = opsnet
date = 2024-01-15
keywords = [...]
```

---

## 2. `pattern_recognition.py`

Responsible for:

* Matching parsed keywords against PostgreSQL metadata
* Scoring datasets using keyword overlap
* Returning the correct S3 object

If no dataset matches, the API returns an **HTTP 404** response.

---

## 3. `clean_data.py`

Responsible for:

* Downloading files from MinIO/S3
* Performing lightweight cleaning
* Returning bytes to FastAPI

Cleaning includes:

* Trim whitespace
* Remove empty rows
* Remove duplicate rows

CSV files larger than **100,000 rows** bypass cleaning for performance.

---

# Frontend Design

The frontend is a Tkinter desktop application consisting of two windows.

## Dashboard Window

Features:

* Search bar
* Autocomplete suggestions
* Search button
* Clear button
* Loading indicator

Errors are displayed using Tkinter message dialogs.

---

## Answer Window

Displays:

* Returned filename
* File icon
* Download capability

Only one answer window exists at a time.

---

# Repository Structure

```text
data-warehouse/
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── src/
│   │   ├── main.py
│   │   ├── api/
|   |   |   ├── routes.py
│   │   ├── db/
|   |   |   ├── session.py
│   │   ├── models/
│   │   ├── services/
|   |   |   ├── parse_query.py
|   |   |   ├── clean_data.py
|   |   |   └── pattern_recognition.py
│   │   └── storage/
|   |       ├── s3.py
│   └── tests/
│       ├── unit/
│       └── integration/
│
├── frontend/
│   ├── main.py
│   ├── dashboard_window.py
│   ├── answer_window.py
│   ├── auto_complete.py
│   ├── feedback_submission.py
│   └── fastapi_server_activator.py
│
├── infra/
│   ├── docker-compose.yml
│   ├── postgres_init.sql
│   └── .env.example
│
├── scripts/
│   ├── upload_to_s3.py
│   └── seed_metadata.py
│
├── data_seeds/
└── README.md
```

---

# Technologies

* Python
* FastAPI
* Tkinter
* PostgreSQL
* SQLAlchemy
* MinIO
* Docker
* boto3
* pandas
* pytest

---

# Installation

## Clone the Repository

```bash
git clone <repository-url>
cd data-warehouse
```

## Configure the Environment

```bash
cd infra
cp .env.example .env
```

## Start the Infrastructure

```bash
docker compose up -d
```

The following services will start:

| Service       | Port |
| ------------- | ---: |
| PostgreSQL    | 5432 |
| MinIO API     | 9000 |
| MinIO Console | 9001 |
| Adminer       | 8080 |
| Backend       | 8000 |

---

# Upload Datasets

Place datasets inside the `data_seeds/` directory.

Run:

```bash
cd scripts
python upload_to_s3.py
```

This uploads all files into the MinIO bucket.

---

# Seed PostgreSQL Metadata

Run:

```bash
cd scripts
python seed_metadata.py
```

This populates:

* `datasets`
* `files`

with metadata corresponding to the uploaded objects.

---

# Running the Backend

From the `backend` directory:

```bash
uvicorn src.main:app --reload
```

The API becomes available at:

```text
http://localhost:8000
```

---

# Running the Frontend

```bash
cd frontend
python main.py
```

The desktop application launches and automatically starts the FastAPI backend if it is not already running.

---

# API Endpoints

## List Available Datasets

```http
GET /datasets
```

Returns metadata for all available datasets.

---

## Query a Dataset

```http
GET /query?q=<natural language query>
```

### Example

```http
GET /query?q=opsnet for 2024-01-15
```

### Response

Returns:

* CSV file
* Response headers:

  * `X-Dataset`
  * `X-File-Date`
  * `X-Rows`

---

# Database Schema

The PostgreSQL database contains four tables.

## `datasets`

Stores logical dataset information.

## `files`

Stores physical S3 object metadata.

## `request_cache`

Logs every request, including:

* Raw query
* Matched dataset
* Response time
* Hit/miss status

## `file_feedback_cache`

Stores user feedback associated with completed requests.

---

# Testing

Unit tests use SQLite for fast execution.

Run:

```bash
pytest backend/tests/unit -v
```
Integration tests use PostgreSQL and MinIO.

---

**Note: Tests for this repo did not use SQLite unit testing. Description is kept for users who want to add their own tests** 

# Project Workflow

1. User submits a natural language query.
2. FastAPI receives the request.
3. `parse_query.py` extracts structured intent.
4. `pattern_recognition.py` searches PostgreSQL metadata.
5. The matching file is located in MinIO.
6. `clean_data.py` downloads and cleans the dataset.
7. FastAPI returns the processed file.
8. Tkinter displays the result.
9. The user may download the file and optionally submit feedback.

---

# Future Improvements

* Deploy using AWS S3
* Integrate AWS Bedrock for advanced query parsing
* Semantic search
* User authentication
* Dataset preview functionality
* Improved ranking algorithm
* Metadata caching
* Additional dataset-specific cleaning pipelines

---
