"""
Daily scheduler for the shop sales email.
Keeps running and runs emailer.py --send every day at 18:00 (computer time).
Leave this terminal open. Stop it with Ctrl + C.

Usage:
    python week5/shop-sales-emailer/scheduler.py
    python week5/shop-sales-emailer/scheduler.py --at 12:53     (for testing)
"""

import argparse
import logging
import subprocess
import sys
import time
from pathlib import Path

import schedule

BASE = Path(__file__).resolve().parent
LOG_FILE = BASE / "email_log.txt"

logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format="%(asctime)s | %(message)s")


def daily_report_job():
    """Run emailer.py --send as a fresh process, so it always uses today's date."""
    try:
        result = subprocess.run(
            [sys.executable, str(BASE / "emailer.py"), "--send"],
            timeout=120,
        )
    except (OSError, subprocess.SubprocessError) as e:
        logging.error(f"SCHEDULER - could not run the emailer ({type(e).__name__})")
        print("The scheduled job could not run. See email_log.txt.")
        return
    if result.returncode == 0:
        logging.info("SCHEDULER - job finished OK")
    else:
        logging.error(f"SCHEDULER - job failed (exit code {result.returncode})")


def main():
    cli = argparse.ArgumentParser(description="Send the daily sales email at a set time every day.")
    cli.add_argument("--at", default="18:00", help="time of day, 24-hour HH:MM (default 18:00)")
    args = cli.parse_args()

    try:
        schedule.every().day.at(args.at).do(daily_report_job)
    except schedule.ScheduleValueError:
        print("--at must look like 18:00 (24-hour time).")
        return 1

    print(f"Scheduler running. The report goes out every day at {args.at}.")
    print("Leave this window open. Press Ctrl + C to stop.")
    try:
        while True:
            schedule.run_pending()
            time.sleep(30)
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())