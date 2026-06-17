volanno-data-toolkit/
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── src/
│   │   ├── main.py                       # FastAPI app entry
│   │   ├── api/
│   │   │   └── routes.py                 # HTTP routes
│   │   ├── db/
│   │   │   ├── session.py                # Postgres connection
│   │   │   └── models.py                 # SQLAlchemy models
│   │   ├── storage/
│   │   │   └── s3.py                     # S3 / MinIO wrapper
│   │   ├── services/
│   │   │   ├── parse_query.py            # Slide 2 module
│   │   │   ├── pattern_recognition.py    # Slide 2 module
│   │   │   └── clean_data.py             # Slide 2 module
│   │   └── models/
│   │       └── schemas.py                # Pydantic request/response
│   └── tests/
│       ├── unit/                         # SQLite-backed
│       └── integration/                  # real Postgres + MinIO
├── frontend/
│   ├── main.py                           # Tkinter entry point
│   ├── dashboard_window.py
│   └── answer_window.py
├── infra/
│   ├── docker-compose.yml
│   ├── .env.example
│   └── postgres_init.sql
├── scripts/
│   ├── upload_to_s3.py
│   └── seed_metadata.py
├── data_seeds/                           # downloaded datasets (gitignored)
└── README.md
