from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List, Mapping

import pandas as pd

import config


FIELD_ORDER = [
    "job_key",
    "job_title",
    "company",
    "location",
    "country",
    "salary",
    "job_type",
    "date_posted",
    "job_url",
    "description",
    "source",
    "scraped_at",
]


def normalize_jobs(jobs: Iterable[Mapping[str, object]]) -> List[dict]:
    normalized = []
    seen = set()

    for job in jobs:
        row = {field: str(job.get(field, "") or "").strip() for field in FIELD_ORDER}
        dedupe_key = row["job_key"] or row["job_url"] or (
            row["job_title"],
            row["company"],
            row["location"],
            row["country"],
        )
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        normalized.append(row)

    return normalized


def export_jobs(
    jobs: Iterable[Mapping[str, object]],
    csv_path: Path = config.CSV_OUTPUT,
    json_path: Path = config.JSON_OUTPUT,
) -> List[dict]:
    rows = normalize_jobs(jobs)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)

    dataframe = pd.DataFrame(rows, columns=FIELD_ORDER)
    dataframe.to_csv(csv_path, index=False, encoding="utf-8")

    with json_path.open("w", encoding="utf-8") as json_file:
        json.dump(rows, json_file, indent=2, ensure_ascii=False)

    return rows


def load_raw_jobs(path: Path = config.RAW_OUTPUT) -> List[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as raw_file:
        data = json.load(raw_file)
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]


def main() -> None:
    rows = export_jobs(load_raw_jobs())
    print(f"Exported {len(rows)} jobs to {config.CSV_OUTPUT} and {config.JSON_OUTPUT}")


if __name__ == "__main__":
    main()
