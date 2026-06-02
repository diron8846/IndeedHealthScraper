from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List


@dataclass(frozen=True)
class Country:
    code: str
    name: str
    domain: str
    default_location: str = ""


COUNTRIES: Dict[str, Country] = {
    "us": Country("us", "United States", "www.indeed.com"),
    "gb": Country("gb", "United Kingdom", "uk.indeed.com"),
    "ca": Country("ca", "Canada", "ca.indeed.com"),
    "au": Country("au", "Australia", "au.indeed.com"),
    "ke": Country("ke", "Kenya", "ke.indeed.com", "Nairobi"),
    "za": Country("za", "South Africa", "za.indeed.com"),
    "in": Country("in", "India", "in.indeed.com"),
    "ie": Country("ie", "Ireland", "ie.indeed.com"),
    "nz": Country("nz", "New Zealand", "nz.indeed.com"),
    "sg": Country("sg", "Singapore", "sg.indeed.com"),
    "ae": Country("ae", "United Arab Emirates", "ae.indeed.com"),
    "de": Country("de", "Germany", "de.indeed.com"),
    "fr": Country("fr", "France", "fr.indeed.com"),
    "es": Country("es", "Spain", "es.indeed.com"),
    "it": Country("it", "Italy", "it.indeed.com"),
    "nl": Country("nl", "Netherlands", "nl.indeed.com"),
    "br": Country("br", "Brazil", "br.indeed.com"),
    "mx": Country("mx", "Mexico", "mx.indeed.com"),
    "jp": Country("jp", "Japan", "jp.indeed.com"),
}


def get_countries(codes: Iterable[str]) -> List[Country]:
    selected: List[Country] = []
    for code in codes:
        normalized = code.strip().lower()
        country = COUNTRIES.get(normalized)
        if country:
            selected.append(country)
    return selected
