"""Match a parsed query against the Postgres metadata."""
from dataclasses import dataclass
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.services.parse_query import ParsedQuery

TEMPORAL_VALUE_KEYWORDS = {
    "recent", "latest", "new", "updated", "current"
} # For words that should not be considered important

@dataclass
class FileRecord:
    file_id: int
    s3_bucket: str
    s3_key: str
    dataset_name: str
    file_date: str
 
def recognize(db: Session, q: ParsedQuery) -> FileRecord | None:
    # Strategy: score each dataset by keyword overlap + dataset_hint match.
    # Pick the highest scorer. Then find the file for the requested date.
 
    candidates = db.execute(text("""
        SELECT id, name, keywords FROM datasets
    """)).all()
 
    best = _score_datasets(candidates, q)
    if best is None:
        return None
 
    # Find the file for the matched dataset + requested date
    if q.file_date is None:
        # No date → return latest file
        row = db.execute(text("""
            SELECT f.id, f.s3_bucket, f.s3_key, d.name, f.file_date
            FROM files f JOIN datasets d ON d.id = f.dataset_id
            WHERE d.id = :ds_id
            ORDER BY f.file_date DESC NULLS LAST
            LIMIT 1
        """), {"ds_id": best}).fetchone()
    else:
        row = db.execute(text("""
            SELECT f.id, f.s3_bucket, f.s3_key, d.name, f.file_date
            FROM files f JOIN datasets d ON d.id = f.dataset_id
            WHERE d.id = :ds_id AND f.file_date = :file_date
            LIMIT 1
        """), {"ds_id": best, "file_date": q.file_date}).fetchone()
 
    return FileRecord(*row) if row else None
 


def _score_datasets(candidates, q: ParsedQuery) -> int | None:
    """Return the id of the best-scoring dataset, or None."""
    scores = {}
    for ds_id, name, keywords in candidates:
        score = 0
        if q.dataset_hint in TEMPORAL_VALUE_KEYWORDS:
            
            for kw in q.keywords:
                if kw not in TEMPORAL_VALUE_KEYWORDS:
                    q.dataset_hint = kw
                    break

        
        if q.dataset_hint and q.dataset_hint in name:
            score += 10

        for kw in (keywords or []):
            
            if kw in q.keywords:
                    score += 1
        if score > 0:
            scores[ds_id] = score
    if not scores:
        return None
    return max(scores, key=scores.get)
