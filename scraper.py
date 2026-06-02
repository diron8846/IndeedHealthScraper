from __future__ import annotations

import json
import logging
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional
from urllib.parse import parse_qs, urlencode, urljoin, urlparse

try:
    import truststore

    truststore.inject_into_ssl()
except Exception:  # pragma: no cover - falls back to certifi/OpenSSL defaults
    pass

import requests
from bs4 import BeautifulSoup

import config
from countries import Country, get_countries
from export import export_jobs

try:
    from fake_useragent import UserAgent
except Exception:  # pragma: no cover - optional dependency fallback
    UserAgent = None


FALLBACK_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]


def setup_logging() -> None:
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(config.LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    logging.info("Using Python executable: %s", sys.executable)


class IndeedHealthScraper:
    def __init__(
        self,
        keyword: str = config.SEARCH_KEYWORD,
        max_results_per_country: int = config.MAX_RESULTS_PER_COUNTRY,
        request_delay: float = config.REQUEST_DELAY,
        proxies: Optional[List[str]] = None,
    ) -> None:
        self.keyword = keyword
        self.max_results_per_country = max_results_per_country
        self.request_delay = request_delay
        self.proxies = proxies or []
        self.session = requests.Session()
        self.user_agent = UserAgent() if UserAgent else None

    def scrape(self, countries: Iterable[Country]) -> List[dict]:
        jobs: List[dict] = []
        for country in countries:
            logging.info("Scraping %s (%s)", country.name, country.domain)
            jobs.extend(self.scrape_country(country))
        return jobs

    def scrape_country(self, country: Country) -> List[dict]:
        jobs: List[dict] = []
        start = 0

        while len(jobs) < self.max_results_per_country:
            html = self.fetch_search_page(country, start)
            if not html:
                break

            page_jobs = self.parse_search_results(html, country)
            if not page_jobs:
                logging.info("No more jobs found for %s at offset %s", country.name, start)
                break

            jobs.extend(page_jobs)
            logging.info("Found %s total jobs for %s", len(jobs), country.name)

            start += 10
            if len(page_jobs) < 10:
                break
            time.sleep(self.request_delay + random.uniform(0, 1.5))

        return jobs[: self.max_results_per_country]

    def fetch_search_page(self, country: Country, start: int = 0) -> str:
        query = {
            "q": self.keyword,
            "l": country.default_location,
            "start": start,
        }
        url = f"https://{country.domain}/jobs?{urlencode(query)}"

        for attempt in range(config.MAX_RETRIES + 1):
            try:
                response = self.session.get(
                    url,
                    headers=self.headers(),
                    proxies=self.proxy_config(),
                    timeout=config.REQUEST_TIMEOUT,
                )
                if response.status_code == 200:
                    return response.text

                logging.warning(
                    "Request failed for %s with status %s",
                    url,
                    response.status_code,
                )
                if response.status_code in {403, 429}:
                    return ""
            except requests.RequestException as exc:
                logging.warning("Request error for %s: %s", url, exc)

            if attempt < config.MAX_RETRIES:
                time.sleep(self.request_delay * (attempt + 1))

        return ""

    def parse_search_results(self, html: str, country: Country) -> List[dict]:
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select("div.job_seen_beacon") or soup.select("div.result")
        embedded_jobs = self.extract_embedded_jobs(html)
        scraped_at = datetime.now(timezone.utc).isoformat()
        jobs: List[dict] = []

        for card in cards:
            title_element = card.select_one("h2 a span[title], h2 a span, h2 span[title], a[data-jk]")
            link_element = card.select_one("h2 a[href], a[data-jk][href], a[href*='/viewjob']")

            job_title = self.text_or_attr(title_element, "title") or self.clean_text(title_element)
            if not job_title:
                continue

            company = self.clean_text(
                card.select_one("[data-testid='company-name'], span.companyName")
            )
            location = self.clean_text(
                card.select_one("[data-testid='text-location'], div.companyLocation, .locationsContainer")
            )
            salary = self.clean_text(
                card.select_one(".salary-snippet-container, .salaryOnly, [data-testid='salary-snippet']")
            )
            metadata = [self.clean_text(item) for item in card.select(".metadata div, .metadata span")]
            description = self.clean_text(card.select_one(".job-snippet, [data-testid='jobsnippet']"))

            raw_url = link_element.get("href", "") if link_element else ""
            job_url = self.normalize_job_url(raw_url, country)
            job_key = (
                card.get("data-jk")
                or (link_element.get("data-jk", "") if link_element else "")
                or self.extract_job_key(job_url)
            )
            embedded = embedded_jobs.get(job_key, {})
            salary = salary or self.format_salary(embedded.get("extractedSalary"), country)
            job_type = self.pick_job_type(metadata) or self.format_job_types(embedded.get("jobTypes"))
            date_posted = (
                self.clean_text(card.select_one("[data-testid='myJobsStateDate'], .date"))
                or str(embedded.get("formattedRelativeTime", "") or "").strip()
            )
            description = description or str(embedded.get("snippet", "") or "").strip()

            jobs.append(
                {
                    "job_key": job_key,
                    "job_title": job_title,
                    "company": company,
                    "location": location,
                    "country": country.name,
                    "salary": salary,
                    "job_type": job_type,
                    "date_posted": date_posted,
                    "job_url": job_url,
                    "description": description,
                    "source": country.domain,
                    "scraped_at": scraped_at,
                }
            )

        return jobs

    def headers(self) -> Dict[str, str]:
        return {
            "User-Agent": self.random_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
        }

    def random_user_agent(self) -> str:
        if self.user_agent:
            try:
                return self.user_agent.random
            except Exception:
                pass
        return random.choice(FALLBACK_USER_AGENTS)

    def proxy_config(self) -> Optional[Dict[str, str]]:
        if not config.USE_PROXY or not self.proxies:
            return None
        proxy = random.choice(self.proxies)
        return {"http": proxy, "https": proxy}

    @staticmethod
    def clean_text(element) -> str:
        if not element:
            return ""
        return " ".join(element.get_text(" ", strip=True).split())

    @staticmethod
    def text_or_attr(element, attr: str) -> str:
        if not element:
            return ""
        value = element.get(attr, "")
        return " ".join(value.split())

    @staticmethod
    def normalize_job_url(raw_url: str, country: Country) -> str:
        if not raw_url:
            return ""
        return urljoin(f"https://{country.domain}", raw_url)

    @staticmethod
    def extract_job_key(job_url: str) -> str:
        if not job_url:
            return ""
        parsed = urlparse(job_url)
        query = parse_qs(parsed.query)
        return query.get("jk", [""])[0]

    @staticmethod
    def extract_embedded_jobs(html: str) -> Dict[str, dict]:
        marker = '"results":'
        start = html.find(marker)
        if start == -1:
            return {}

        decoder = json.JSONDecoder()
        try:
            results, _ = decoder.raw_decode(html[start + len(marker) :])
        except json.JSONDecodeError:
            return {}

        jobs = {}
        for result in results if isinstance(results, list) else []:
            if not isinstance(result, dict):
                continue
            job_key = result.get("jobkey") or result.get("jobKey")
            if job_key:
                jobs[str(job_key)] = result
        return jobs

    @staticmethod
    def format_salary(salary: object, country: Country) -> str:
        if not isinstance(salary, dict):
            return ""

        minimum = salary.get("min")
        maximum = salary.get("max")
        salary_type = str(salary.get("type", "") or "").replace("_", " ").title()
        currency = {
            "us": "$",
            "ca": "$",
            "au": "$",
            "gb": "GBP ",
            "za": "R",
            "in": "INR ",
            "ie": "EUR ",
            "de": "EUR ",
            "fr": "EUR ",
            "es": "EUR ",
            "it": "EUR ",
            "nl": "EUR ",
            "jp": "JPY ",
        }.get(country.code, "")

        def format_amount(value: object) -> str:
            if not isinstance(value, (int, float)):
                return ""
            if value <= 0:
                return ""
            if isinstance(value, float) and not value.is_integer():
                amount = f"{value:,.2f}".rstrip("0").rstrip(".")
            else:
                amount = f"{value:,.0f}"
            return f"{currency}{amount}"

        min_text = format_amount(minimum)
        max_text = format_amount(maximum)
        if min_text and max_text and min_text != max_text:
            text = f"{min_text} - {max_text}"
        else:
            text = min_text or max_text

        if text and salary_type:
            return f"{text} {salary_type.lower()}"
        return text
    @staticmethod
    def format_job_types(job_types: object) -> str:
        if not isinstance(job_types, list):
            return ""
        values = [str(item).strip() for item in job_types if str(item).strip()]
        return ", ".join(values)

    @staticmethod
    def pick_job_type(metadata: Iterable[str]) -> str:
        known_types = (
            "full-time",
            "part-time",
            "contract",
            "temporary",
            "internship",
            "permanent",
            "casual",
        )
        for item in metadata:
            lowered = item.lower()
            if any(job_type in lowered for job_type in known_types):
                return item
        return ""


def save_raw_jobs(jobs: List[dict], path: Path = config.RAW_OUTPUT) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as raw_file:
        json.dump(jobs, raw_file, indent=2, ensure_ascii=False)


def run_scraper() -> List[dict]:
    setup_logging()
    countries = get_countries(config.COUNTRY_CODES)
    if not countries:
        logging.warning("No valid countries configured. Check COUNTRY_CODES.")
        return []

    scraper = IndeedHealthScraper(proxies=config.PROXY_LIST)
    jobs = scraper.scrape(countries)
    if not jobs:
        logging.error(
            "No jobs were scraped. Indeed likely blocked these requests or all configured domains failed. "
            "Existing output files were left unchanged."
        )
        return []

    save_raw_jobs(jobs)
    exported = export_jobs(jobs)
    logging.info("Exported %s jobs", len(exported))
    return exported


if __name__ == "__main__":
    run_scraper()

