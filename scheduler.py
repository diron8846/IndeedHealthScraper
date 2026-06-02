from __future__ import annotations

import logging
import time

import schedule

import config
from scraper import run_scraper, setup_logging


def scheduled_run() -> None:
    logging.info("Starting scheduled scraper run")
    try:
        run_scraper()
    except Exception:
        logging.exception("Scheduled scraper run failed")


def main() -> None:
    setup_logging()
    schedule.every().day.at(config.SCHEDULE_TIME).do(scheduled_run)
    logging.info("Scheduler started. Daily run time: %s", config.SCHEDULE_TIME)

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
