"""Fetch a matched file from S3 and apply light cleaning."""
import io
import pandas as pd
from src.storage.s3 import get_object_bytes, object_exists
from src.services.pattern_recognition import FileRecord
 
class FileMissingError(Exception):
    pass
 
def fetch_and_clean(rec: FileRecord) -> tuple[bytes, dict]:
    if not object_exists(rec.s3_bucket, rec.s3_key):
        raise FileMissingError(f"s3://{rec.s3_bucket}/{rec.s3_key}")
 
    raw = get_object_bytes(rec.s3_bucket, rec.s3_key)
 
    # Decide cleaning by extension
    if rec.s3_key.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(raw), dtype=str)
        df = _basic_clean(df)
        out = df.to_csv(index=False).encode("utf-8")
        meta = {"rows": len(df), "columns": list(df.columns)}
    else:
        # Pass through for non-CSV (Parquet, JSON, etc.)
        out = raw
        meta = {"bytes": len(raw)}
 
    return out, meta
 
def _basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    # Strip whitespace, drop fully-empty rows, dedup
    df = df.apply(lambda c: c.str.strip() if c.dtype == "object" else c)
    df = df.dropna(how="all")
    df = df.drop_duplicates()
    return df
