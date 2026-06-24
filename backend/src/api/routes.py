import time
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.db.session import get_db
from src.services import parse_query, pattern_recognition, clean_data
 
router = APIRouter()
 
@router.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT name, description, refresh_cadence,
               (SELECT COUNT(*) FROM files f WHERE f.dataset_id = d.id) AS file_count
        FROM datasets d ORDER BY name
    """)).all()
    return [dict(r._mapping) for r in rows]
 
@router.get("/query")
def query(q: str, db: Session = Depends(get_db)):
    """Natural-language query endpoint. Returns the file or an error."""
    start = time.monotonic()
 
    # 1. parse
    parsed = parse_query.parse(q)
 
    # 2. pattern recognition
    rec = pattern_recognition.recognize(db, parsed)
    if rec is None:
        _log(db, q, parsed, None, "miss", start)
        raise HTTPException(404, detail=f"No file matched the query: {q!r}")
 
    # 3. clean + return
    try:
        body, meta = clean_data.fetch_and_clean(rec)
    except clean_data.FileMissingError as e:
        _log(db, q, parsed, rec.file_id, "error", start)
        raise HTTPException(404, detail=f"Matched metadata but S3 object missing: {e}")
 
    _log(db, q, parsed, rec.file_id, "hit", start)
    headers = {
        "X-Dataset": rec.dataset_name,
        "X-File-Date": str(rec.file_date),
        "X-Rows": str(meta.get("rows", "")),
    }
    return Response(content=body, media_type="text/csv", headers=headers)
 
def _log(db, raw, parsed, file_id, status, start): # Logs query data into request_cache table
    ms = int((time.monotonic() - start) * 1000)
    db.execute(text("""
        INSERT INTO request_cache (raw_query, parsed_dataset, parsed_date,
                                   file_id, status, response_time_ms)
        VALUES (:raw, :ds, :dt, :file_id, :status, :ms)
    """), {"raw": raw, "ds": parsed.dataset_hint,
           "dt": parsed.file_date, "file_id": file_id,
           "status": status, "ms": ms})
    db.commit()

