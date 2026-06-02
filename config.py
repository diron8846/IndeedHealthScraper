from __future__ import annotations

import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


def _get_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return float(value)
    except ValueError:
        return default


def _get_list(name: str, default: List[str]) -> List[str]:
    value = os.getenv(name)
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


SEARCH_KEYWORD = os.getenv("SEARCH_KEYWORD", "health")
MAX_RESULTS_PER_COUNTRY = _get_int("MAX_RESULTS_PER_COUNTRY", 100)
REQUEST_DELAY = _get_float("REQUEST_DELAY", 3.0)
OUTPUT_DIR = BASE_DIR / os.getenv("OUTPUT_DIR", "output")
LOG_DIR = BASE_DIR / os.getenv("LOG_DIR", "logs")
USE_PROXY = _get_bool("USE_PROXY", False)
PROXY_LIST = _get_list("PROXY_LIST", [])
COUNTRY_CODES = _get_list("COUNTRY_CODES", ["us", "gb", "ca", "au", "ke", "za", "in"])
SCHEDULE_TIME = os.getenv("SCHEDULE_TIME", "06:00")

CSV_OUTPUT = OUTPUT_DIR / "jobs.csv"
JSON_OUTPUT = OUTPUT_DIR / "jobs.json"
RAW_OUTPUT = OUTPUT_DIR / "latest_jobs_raw.json"
LOG_FILE = LOG_DIR / "scraper.log"

REQUEST_TIMEOUT = _get_int("REQUEST_TIMEOUT", 20)
MAX_RETRIES = _get_int("MAX_RETRIES", 2)
