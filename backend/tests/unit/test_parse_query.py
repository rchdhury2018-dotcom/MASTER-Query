from src.services.parse_query import parse
 
def test_iso_date():
    q = parse("opsnet for 2024-01-15")
    assert str(q.file_date) == "2024-01-15"
    assert "opsnet" in q.keywords
 
def test_us_date():
    q = parse("opsnet for 01/15/2024")
    assert str(q.file_date) == "2024-01-15"
 
def test_no_date_returns_none():
    q = parse("just give me opsnet")
    assert q.file_date is None
    assert q.dataset_hint == "opsnet"

def test_dataset_hint():
    q = parse("01/15/2024 nhts files")
    assert q.dataset_hint == "nhts"
