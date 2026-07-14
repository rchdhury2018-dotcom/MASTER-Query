"""Parse raw query strings into structured intent.
 
Start simple. Begin with a regex/keyword approach. Upgrade to a small
LLM call later if needed (Bedrock Claude is in Volanno's stack).
"""
import re
from dataclasses import dataclass
from datetime import date


DATE_PATTERNS = [
    (r"(\d{4})-(\d{2})-(\d{2})", "i"),                          # 2024-01-15
    (r"(\d{1,2})/(\d{1,2})/(\d{4})", "us"),                      # 01/15/2024
    (r"(?:January|February|...) (\d{1,2}),? (\d{4})", "text"), # The tuple was added to identify the kind of pattern
]
MONTHS = {
    "January": 1, "February": 2, "March": 3,
    "April": 4, "May": 5, "June": 6,
    "July": 7, "August": 8, "September": 9,
    "October": 10, "November": 11, "December": 12
}

STOPWORDS = {
    "what", "the", "is", "a", "an", "and", "or", "in", "on",
    "to", "for", "of", "with", "by", "as", "at", "it", 
    "this", "that", "these", "those", "be", "are", "was", "were", "been", 
    "i", "you", "he", "she", "they", "we", "how", "why", "when", "where",
    "are", "just", "give", "me"
}
 
@dataclass
class ParsedQuery:
    raw: str
    dataset_hint: str | None       # raw text that might name a dataset
    file_date: date | None
    keywords: list[str]            # tokens for pattern_recognition
 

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


def _tokenize(text) -> list[str]:
    if "?" in text:
        text = text.strip("?")
    tokens = []
    words = re.findall(r"\b\w+\b", text.lower()) # Finds all sequence of word characters that are word bounded
    for word in words:
        if "(" and ")" in word:
            word = word.strip("(")
            word = word.strip(")")
        if ":" in word:
            word = word.strip(":")
        if "," in word:
            word = word.strip(",")

        if word.lower() not in STOPWORDS:
            if "-" in word: # If a word has "-," it might likely be a range of years or just joint words
                tokens.extend(word.split("-"))
            else:
                tokens.append(word)
    
    return tokens

def _is_date_token(token):
    return (
        token.isdigit() or
        re.fullmatch(r"\d{4}-\d{2}-\d{2}", token) or
        re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", token) or
        re.fullmatch(r"(?:January|February|...) (\d{1,2}),? (\d{4})", token)
    )

def _extract_dataset_hint(text):
    if not text:
          return None
     
    if "?" in text:
          text = text.strip("?")

    tokens = _tokenize(text)

    # Take first noun-word as fallback

    for token in tokens:
        if not _is_date_token(token):
            return token
    return None


def parse(raw_query: str) -> ParsedQuery:
    text = raw_query.lower().strip()
    # 1. Extract date
    file_date = None
    for pat, kind in DATE_PATTERNS: # Checks the kind of pattern
        m = re.search(pat, raw_query)
        if m:
            try:
                file_date = _parse_date(m, kind)        
                break                         
            except ValueError:
                continue
 
    # 2. Extract dataset hint (first noun-like token, or explicit dataset name)
    dataset_hint = _extract_dataset_hint(text)
 
    # 3. Keywords for pattern recognition (drop stopwords)
    keywords = _tokenize(text)
 
    return ParsedQuery(
        raw=raw_query,
        dataset_hint=dataset_hint,
        file_date=file_date,
        keywords=keywords,
    )
 
# helpers _parse_date, _extract_dataset_hint, _tokenize ...
