from unittest.mock import MagicMock
from sqlalchemy import text
from src.services.parse_query import ParsedQuery
from src.services.pattern_recognition import recognize
 
def _seed(db):
    db.execute(text("INSERT INTO datasets (id, name, keywords) VALUES (1, 'opsnet', 'ops,departures,arrivals')"))
    db.execute(text("INSERT INTO datasets (id, name, keywords) VALUES (2, 'bts_on_time', 'delays,on time,flight')"))
    db.execute(text("INSERT INTO files (id, dataset_id, s3_key, s3_bucket, file_date) "
                    "VALUES (10, 1, 'opsnet/2024-01-15.csv', 'test', '2024-01-15')"))
    db.commit()
 
def test_match_by_dataset_hint(db):
    _seed(db)
    q = ParsedQuery(raw="opsnet 2024-01-15", dataset_hint="opsnet",
                    file_date="2024-01-15", keywords=["opsnet"])
    rec = recognize(db, q)
    assert rec is not None
    assert rec.dataset_name == "opsnet"
 
def test_no_match_returns_none(db):
    _seed(db)
    q = ParsedQuery(raw="banana", dataset_hint="banana",
                    file_date=None, keywords=["banana"])
    assert recognize(db, q) is None
