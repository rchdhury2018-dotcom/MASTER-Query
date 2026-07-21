"""Fetch a matched file from S3 and apply light cleaning."""
import io
import pandas as pd
from src.storage.s3 import get_object_bytes, object_exists
from src.services.pattern_recognition import FileRecord
#import time
class FileMissingError(Exception):
    pass

def _read_csv(raw: bytes) -> pd.DataFrame:
    for encoding in ("utf-8", "utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(
                io.BytesIO(raw),
                dtype=str,
                encoding=encoding
            )
        except UnicodeDecodeError:
            pass

    raise ValueError("Unable to decode CSV using supported encodings.")

def fetch_and_clean(rec: FileRecord) -> tuple[bytes, dict]:
    if not object_exists(rec.s3_bucket, rec.s3_key):
        raise FileMissingError(f"s3://{rec.s3_bucket}/{rec.s3_key}")
    #start = time.time()
    raw = get_object_bytes(rec.s3_bucket, rec.s3_key)
    #print("S3 download:", time.time() - start)
    # Decide cleaning by extension
    if rec.s3_key.endswith(".csv"):
        df = _read_csv(raw)
        #print("CSV load:", time.time() - start)
        if len(df) >= 100000: # This checks if the number of rows is 100,000 or more. And if it is, then data will not be cleaned
            out = raw
            meta = {"bytes": len(raw)}
            return out, meta
        df = _basic_clean(df)
        #print("Cleaning:", time.time() - start)
        out = df.to_csv(index=False).encode("utf-8")
        meta = {"rows": len(df), "columns": list(df.columns)}
    else:
        # Pass through for non-CSV (Parquet, JSON, etc.)
        out = raw
        meta = {"bytes": len(raw)}
 
    return out, meta
 
def _basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    # Strip whitespace, drop fully-empty rows, dedup
    df = df.apply(lambda c: c.str.strip() if c.dtype == "object" else c) # This checks each column and strips the values
    df = df.dropna(how="all")
    df = df.drop_duplicates()
    return df
