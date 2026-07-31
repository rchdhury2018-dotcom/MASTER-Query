'''
MONTH = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

def expand_years(keywords):
    years = sorted(int(k) for k in keywords if k.isdigit() and len(k) == 4) # Checks if start and end years exist and sorts them

    expanded = []
    if len(years) >= 2:
        start, end = years[0], years[-1] 
        expanded.extend(str(y) for y in range(start, end + 1)) # Expands the range between start and end years

    # Add non-year keywords
    expanded.extend(k for k in keywords if not (k.isdigit() and len(k) == 4))

    return expanded

def month_key(month):
    return MONTH[month]

def expand_months(keywords):
    months = [k for k in keywords if k in MONTH]
    months.sort(key=month_key)
    start, end = months[0], months[-1]
    indexes = [k for k in range(MONTH[start], MONTH[end] + 1)]
    expanded = []
    for month, index in MONTH.items():
        if index in indexes:
            expanded.append(month)
    expanded.extend(k for k in keywords if k not in MONTH)
    return expanded

print(expand_months(["fry", "steamship", "authority", "woods hole", "november", "martha's vineyard", "ferry", "schedule", "june", "2026"]))

import re
from dataclasses import dataclass
from datetime import date
import psycopg
import os
from dotenv import load_dotenv
from pathlib import Path
<- Use when calling to DB
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
ENV_PATH = BASE_DIR /"infra" / ".env"
DB_URL = os.getenv("DATABASE_URL")
with psycopg.connect(DB_URL, autocommit=True) as conn, conn.cursor() as cur: # Extracts dataset names from aviation_metadata db
    cur.execute("SELECT name FROM datasets")
    dataset_names = [row[0] for row in cur.fetchall()]


DATE_PATTERNS = [
    (r"(\d{4})-(\d{2})-(\d{2})", "i"),                          # 2024-01-15
    (r"(\d{1,2})/(\d{1,2})/(\d{4})", "us"),                      # 01/15/2024
    (r"(?:January|February|...) (\d{1,2}),? (\d{4})", "text"),
]

STOPWORDS = {
    "what", "the", "is", "a", "an", "and", "or", "in", "on",
    "to", "for", "of", "with", "by", "as", "at", "it", 
    "this", "that", "these", "those", "be", "are", "was", "were", "been", 
    "i", "you", "he", "she", "they", "we", "how", "why", "when", "where",
    "are"
}

MONTHS = {
    "January": 1, "February": 2, "March": 3,
    "April": 4, "May": 5, "June": 6,
    "July": 7, "August": 8, "September": 9,
    "October": 10, "November": 11, "December": 12
}

DATE_PATTERNS_COUNT = 0 # Keeps track of pattern conditon

def _parse_date(match, kind) -> date:
    # The .group function is used on the match regex object to extract the matched text
    if kind == "i": # The condition executes for the first date pattern in the DATE_PATTERN list
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3))) 
    elif kind == "us": # The condition executes for the second date pattern in the DATE_PATTERN list
        return date(int(match.group(3)), int(match.group(1)), int(match.group(2)))
    elif kind == "text":
         match = match.group().split() 
         for key, value in MONTHS.items(): 
            month = match[0] 
            day = match[1].strip(",") 
            year = match[2] 
            if (month == key): 
                 return date(int(year), int(value), int(day))
              

def _extract_dataset_hint(text):
    if not text:
          return None
     
    if "?" in text:
          text.strip("?")

    # 1. S3/path-style input (best signal)
    if "/" in text:
        return text.split("/")[0]

    # 2. take first word as fallback
    return text.split()[0]


   
def _tokenize(text) -> list[str]:
    if "?" in text:
        text.strip("?")
    tokens = []
    words = re.findall(r"\b\w+\b", text.lower())
    for word in words:
        if word not in STOPWORDS:
            tokens.append(word)
    
    return tokens
    
     

raw_query = "What are the nts files January 6, 2004"
text = raw_query.lower().strip()
    # 1. Extract date
print(_tokenize(text))
file_date = None
for pat, kind in DATE_PATTERNS: # Checks the kind of pattern
        m = re.search(pat, raw_query)
        if m:
            try:
                file_date = _parse_date(m, kind)        
                break                         
            except ValueError:
                continue
            
print(file_date)
'''