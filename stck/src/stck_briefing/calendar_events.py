from __future__ import annotations

from datetime import datetime
import re

import requests
from bs4 import BeautifulSoup

from .models import CalendarEvent


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )
}

BLS_CPI_URL = "https://www.bls.gov/schedule/news_release/cpi.htm"
BLS_EMPSIT_URL = "https://www.bls.gov/schedule/news_release/empsit.htm"
FOMC_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
BOJ_URL = "https://www.boj.or.jp/en/mopo/mpmsche_minu/index.htm/"

MONTH_MAP = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def fetch_upcoming_market_calendar(now: datetime, limit: int = 4) -> list[CalendarEvent]:
    candidates: list[CalendarEvent] = []
    for fetcher in (
        fetch_next_cpi_event,
        fetch_next_employment_event,
        fetch_next_fomc_event,
        fetch_next_boj_event,
    ):
        try:
            event = fetcher(now)
        except Exception:
            event = None
        if event:
            candidates.append(event)
    candidates.sort(key=lambda event: datetime.strptime(event.event_date, "%B %d, %Y"))
    return candidates[:limit]


def fetch_next_cpi_event(now: datetime) -> CalendarEvent | None:
    text = fetch_text(BLS_CPI_URL)
    next_date = first_upcoming_date(extract_month_day_year_dates(text), now)
    if not next_date:
        return None
    return CalendarEvent(
        name="US CPI",
        event_date=next_date,
        source="BLS",
        watchpoint="헤드라인보다 core inflation과 장기금리 반응, Nasdaq 선물 동조 여부를 같이 봐야 합니다.",
    )


def fetch_next_employment_event(now: datetime) -> CalendarEvent | None:
    text = fetch_text(BLS_EMPSIT_URL)
    next_date = first_upcoming_date(extract_month_day_year_dates(text), now)
    if not next_date:
        return None
    return CalendarEvent(
        name="US Nonfarm Payrolls",
        event_date=next_date,
        source="BLS",
        watchpoint="헤드라인 고용자수보다 임금과 실업률, 금리 인하 기대 변화가 더 중요합니다.",
    )


def fetch_next_fomc_event(now: datetime) -> CalendarEvent | None:
    text = fetch_text(FOMC_URL)
    candidates = extract_fomc_dates(text, now.year)
    next_date = first_upcoming_datetime(candidates, now)
    if not next_date:
        return None
    return CalendarEvent(
        name="FOMC",
        event_date=next_date.strftime("%B %d, %Y"),
        source="Federal Reserve",
        watchpoint="점도표와 Powell 기자회견의 톤, 장기금리와 성장주 상대강도를 같이 봐야 합니다.",
    )


def fetch_next_boj_event(now: datetime) -> CalendarEvent | None:
    text = fetch_text(BOJ_URL)
    candidates = extract_boj_dates(text, now.year)
    next_date = first_upcoming_datetime(candidates, now)
    if not next_date:
        return None
    return CalendarEvent(
        name="BOJ Monetary Policy Meeting",
        event_date=next_date.strftime("%B %d, %Y"),
        source="BOJ",
        watchpoint="엔화, 일본 금융주, 한국 수출주와 장기금리 민감도를 같이 봐야 합니다.",
    )


def fetch_text(url: str) -> str:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    return soup.get_text(" ", strip=True)


def extract_month_day_year_dates(text: str) -> list[str]:
    full_months = (
        "January|February|March|April|May|June|July|August|September|October|November|December|"
        "Jan\\.?|Feb\\.?|Mar\\.?|Apr\\.?|May|Jun\\.?|Jul\\.?|Aug\\.?|Sep\\.?|Oct\\.?|Nov\\.?|Dec\\.?"
    )
    pattern = re.compile(rf"\b({full_months})\s+\d{{1,2}},\s+\d{{4}}\b")
    unique: list[str] = []
    seen: set[str] = set()
    for matched in pattern.finditer(text):
        value = normalize_date_string(matched.group(0))
        if value in seen:
            continue
        seen.add(value)
        unique.append(value)
    return unique


def extract_fomc_dates(text: str, year: int) -> list[datetime]:
    section = extract_year_section(text, year, next_year=year + 1)
    if not section:
        return []
    pattern = re.compile(
        r"\b("
        r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
        r")/?("
        r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
        r")?\s+(\d{1,2})-(\d{1,2})\b"
    )
    dates: list[datetime] = []
    for month1, month2, _start_day, end_day in pattern.findall(section):
        month = month2 or month1
        try:
            dates.append(datetime(year, MONTH_MAP[month.lower()], int(end_day)))
        except ValueError:
            continue
    return dates


def extract_boj_dates(text: str, year: int) -> list[datetime]:
    section = extract_year_section(text, year, next_year=year + 1)
    if not section:
        return []
    pattern = re.compile(
        r"\b("
        r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
        r")\.?\s+(\d{1,2})-(\d{1,2})\b"
    )
    dates: list[datetime] = []
    for month, _start_day, end_day in pattern.findall(section):
        try:
            dates.append(datetime(year, MONTH_MAP[month.lower()], int(end_day)))
        except ValueError:
            continue
    return dates


def extract_year_section(text: str, year: int, next_year: int) -> str:
    start = text.find(str(year))
    if start == -1:
        return ""
    end = text.find(str(next_year), start + 1)
    return text[start:end] if end != -1 else text[start:]


def normalize_date_string(value: str) -> str:
    month, rest = value.split(" ", 1)
    month_key = month.replace(".", "")[:3].lower()
    if month_key in MONTH_MAP:
        normalized = datetime(2000, MONTH_MAP[month_key], 1).strftime("%B")
        return f"{normalized} {rest}"
    return value


def first_upcoming_date(candidates: list[str], now: datetime) -> str | None:
    dated: list[tuple[datetime, str]] = []
    for candidate in candidates:
        try:
            dt = datetime.strptime(candidate, "%B %d, %Y")
        except ValueError:
            continue
        dated.append((dt, candidate))
    dated.sort(key=lambda item: item[0])
    for dt, candidate in dated:
        if dt.date() >= now.date():
            return candidate
    return None


def first_upcoming_datetime(candidates: list[datetime], now: datetime) -> datetime | None:
    ordered = sorted(candidates)
    for candidate in ordered:
        if candidate.date() >= now.date():
            return candidate
    return None
