# Indeed Health Jobs Scraper

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square)
![Data](https://img.shields.io/badge/Output-CSV%20%7C%20JSON-orange?style=flat-square)

> A recurring web scraper that collects health job listings from Indeed across multiple countries and exports structured CSV and JSON files.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Output Format](#output-format)
- [Scheduling](#scheduling)
- [Responsible Use](#responsible-use)
- [Disclaimer](#disclaimer)

## Overview

This scraper collects health-related job listings from Indeed country domains. It is designed for recurring automated runs and exports clean data ready for analysis or database ingestion.

| Property | Value |
| --- | --- |
| Target Site | Indeed country domains |
| Job Field | Health, Nursing, Doctor, Pharmacy, Public Health |
| Coverage | Configurable list of countries |
| Output | CSV and JSON |
| Run Type | Manual or scheduled |

## Features

- Scrapes health jobs from configured Indeed country domains
- Exports data to both CSV and JSON
- Configurable request delay and result limits
- Optional proxy configuration
- Deduplicates listings by URL and job key
- Supports recurring scheduled runs
- Detailed logging for monitoring
- Environment-variable based configuration

## Project Structure

```text
indeed-health-scraper/
├── scraper.py
├── countries.py
├── export.py
├── scheduler.py
├── config.py
├── requirements.txt
├── .env.example
├── output/
│   └── .gitkeep
├── logs/
│   └── .gitkeep
└── README.md
```

## Requirements

- Python 3.9 or higher
- pip

## Installation

```bash
git clone https://github.com/your-username/indeed-health-scraper.git
cd indeed-health-scraper
python -m venv venv
```

On macOS/Linux:

```bash
source venv/bin/activate
```

On Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set up environment variables:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

## Configuration

Edit `.env` or update defaults in `config.py`.

```env
SEARCH_KEYWORD=health
MAX_RESULTS_PER_COUNTRY=100
REQUEST_DELAY=3
OUTPUT_DIR=output
LOG_DIR=logs
USE_PROXY=false
PROXY_LIST=
COUNTRY_CODES=us,gb,ca,au,ke,za,in
SCHEDULE_TIME=06:00
```

`COUNTRY_CODES` controls which country domains are scraped. Available country codes are defined in `countries.py`.

## Usage

Run once manually:

```bash
python scraper.py
```

Run on a recurring schedule:

```bash
python scheduler.py
```

Export existing collected data:

```bash
python export.py
```

## Output Format

CSV is written to `output/jobs.csv`.

| job_title | company | location | country | salary | job_type | date_posted | job_url |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nurse RN | Example Hospital | Nairobi | Kenya | KES 80,000 | Full-time | 2026-06-02 | https://... |

JSON is written to `output/jobs.json`.

```json
[
  {
    "job_title": "Nurse RN",
    "company": "Example Hospital",
    "location": "Nairobi",
    "country": "Kenya",
    "salary": "KES 80,000",
    "job_type": "Full-time",
    "date_posted": "2026-06-02",
    "job_url": "https://ke.indeed.com/...",
    "description": "We are looking for a..."
  }
]
```

## Scheduling

Linux/macOS cron job, daily at 06:00:

```bash
0 6 * * * /path/to/venv/bin/python /path/to/scheduler.py
```

Windows Task Scheduler:

```text
Action: Start a program
Program: python
Arguments: C:\path\to\scheduler.py
Trigger: Daily at 06:00
```

## Responsible Use

Use conservative limits, add reasonable delays, and review Indeed's current terms before running the scraper. This project does not bypass CAPTCHAs, authentication, paywalls, or access controls.

## Disclaimer

This tool is for research and data analysis purposes only. Review Indeed's Terms of Service before use. The author is not responsible for misuse.

## Author

Diron Mutuku Revival

- GitHub: [@diron8846](https://github.com/diron8846)
- Email: dironmutukurevival@gmail.com

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
