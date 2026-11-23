"""
Job Trend Scraper (practice version)
------------------------------------
Collects listings from quotes.toscrape.com, a site built for scraping practice,
and saves them to a CSV. A quote stands in for a job listing:
    quote text -> job title    author -> company    tags -> skills    author page -> listing link

Usage:
    python week5/job-trend-scraper/scraper.py             up to 10 pages
    python week5/job-trend-scraper/scraper.py --pages 1   just the first page

Output: week5/job-trend-scraper/output/quotes_YYYY-MM-DD.csv

Rules the script follows: it reads robots.txt first, waits between requests,
identifies itself, never leaves the starting site, and collects no personal data.
"""

import argparse
import csv
import time
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

START_URL = "https://quotes.toscrape.com/"
USER_AGENT = "StudentScraper/1.0 (learning project)"
AGENT_NAME = USER_AGENT.split("/")[0]
HEADERS = {"User-Agent": USER_AGENT}
DELAY_SECONDS = 1.0
DEFAULT_PAGES = 10
HARD_PAGE_LIMIT = 50
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
FIELDS = ["quote", "author", "tags", "author_url", "page", "scraped_on"]


def load_robots(url):
    """Read the site's robots.txt. Returns a parser, or None if we should not continue."""
    parts = urlsplit(url)
    robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
    try:
        response = requests.get(robots_url, headers=HEADERS, timeout=10)
    except requests.exceptions.RequestException:
        print("Could not read robots.txt, so the scraper will not run. Check your internet.")
        return None
    parser = RobotFileParser()
    if response.status_code == 200:
        parser.parse(response.text.splitlines())
    elif response.status_code == 404:
        parser.parse([])  # no robots.txt: the site publishes no restrictions
    else:
        print(f"robots.txt returned status {response.status_code}, so the scraper will not run.")
        return None
    return parser


def fetch_page(url, retries=3):
    """Download a page. Retries only temporary problems. Returns the response, or None."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
        except requests.exceptions.RequestException:
            print(f"  Attempt {attempt}: could not connect.")
        else:
            code = response.status_code
            if code == 200:
                return response
            if code == 429 or code >= 500:
                print(f"  Attempt {attempt}: the server answered {code} (temporary).")
            else:
                print(f"  The server answered {code}. Not retrying.")
                return None
        if attempt < retries:
            time.sleep(2 * attempt)
    return None


def parse_quotes(soup, page_url, page_number, scraped_on):
    """Extract every listing on a page. Returns (rows, skipped)."""
    rows, skipped = [], 0
    for block in soup.find_all("div", class_="quote"):
        text = block.find("span", class_="text")
        author = block.find("small", class_="author")
        if text is None or author is None:
            skipped += 1  # layout is not what we expected: count it, do not crash
            continue
        about = author.find_next_sibling("a", href=True)
        tags = [a.get_text(strip=True) for a in block.select("div.tags a.tag")]
        rows.append({
            "quote": text.get_text(strip=True).strip("\u201c\u201d"),
            "author": author.get_text(strip=True),
            "tags": "; ".join(tags),
            "author_url": urljoin(page_url, about["href"]) if about else "",
            "page": page_number,
            "scraped_on": scraped_on,
        })
    return rows, skipped


def safe_cell(value):
    """Stop text that starts with = + - or @ from running as a formula in Excel."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def save_csv(rows):
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / f"quotes_{date.today().isoformat()}.csv"
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for row in rows:
                writer.writerow({key: safe_cell(value) for key, value in row.items()})
    except OSError:
        print("Could not save the CSV. Is it open in Excel? Close it and try again.")
        return None
    return path


def print_summary(rows, skipped):
    print(f"\nCollected {len(rows)} listings ({skipped} skipped because a field was missing).")
    tag_counts = Counter(t for r in rows for t in r["tags"].split("; ") if t)
    print("Most common tags (the 'skills in demand' idea):")
    for tag, count in tag_counts.most_common(5):
        print(f"  {tag:<16} {count}")
    author_counts = Counter(r["author"] for r in rows)
    print("Most listed authors (the 'top employers' idea):")
    for author, count in author_counts.most_common(3):
        print(f"  {author:<25} {count}")


def main():
    cli = argparse.ArgumentParser(description="Collect listings from the practice site into a CSV file.")
    cli.add_argument("--pages", type=int, default=DEFAULT_PAGES, help="maximum pages to fetch (default 10)")
    args = cli.parse_args()
    max_pages = max(1, min(args.pages, HARD_PAGE_LIMIT))

    robots = load_robots(START_URL)
    if robots is None:
        return 1
    delay = max(DELAY_SECONDS, robots.crawl_delay(AGENT_NAME) or 0)
    home = urlsplit(START_URL).netloc

    rows, skipped, failed = [], 0, False
    visited, url, page = set(), START_URL, 1
    today = date.today().isoformat()

    while url and page <= max_pages and url not in visited:
        visited.add(url)
        if not robots.can_fetch(AGENT_NAME, url):
            print(f"robots.txt does not allow {url}. Stopping.")
            break

        print(f"Page {page}: {url}")
        response = fetch_page(url)
        if response is None:
            print("Giving up on this page. Saving what was collected so far.")
            failed = True
            break

        soup = BeautifulSoup(response.content, "html.parser")
        page_rows, page_skipped = parse_quotes(soup, url, page, today)
        rows.extend(page_rows)
        skipped += page_skipped
        if page == 1 and not page_rows:
            print("No listings found on the first page. The site's layout may have changed.")
            failed = True
            break

        next_link = soup.select_one("li.next a[href]")
        url = urljoin(url, next_link["href"]) if next_link else None
        if url and urlsplit(url).netloc != home:
            url = None  # never follow a link to another site
        page += 1
        if url and page <= max_pages:
            time.sleep(delay)

    if not rows:
        print("Nothing was collected, so no file was written.")
        return 1

    path = save_csv(rows)
    if path is None:
        return 1
    print_summary(rows, skipped)
    print(f"\nSaved to {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())