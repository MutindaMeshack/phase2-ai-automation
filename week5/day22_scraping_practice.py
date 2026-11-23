"""
Web scraping practice (Day 22)
------------------------------
Steps 1 to 4 of the lesson on books.toscrape.com, a site built for practice.
Fetches ONE page, extracts the title, price and star rating of each book,
and saves them to week5/practice_output/books.csv.

Usage:
    python week5/day22_scraping_practice.py
"""

import csv
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/"
OUTPUT = Path(__file__).resolve().parent / "practice_output" / "books.csv"
HEADERS = {"User-Agent": "StudentScraper/1.0 (learning project)"}


def fetch_page(url, retries=3):
    """Download a page. Retries only temporary problems. Returns the response, or None."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
        except requests.exceptions.RequestException:
            print(f"Attempt {attempt}: could not connect.")
        else:
            code = response.status_code
            if code == 200:
                return response
            if code == 429 or code >= 500:
                print(f"Attempt {attempt}: the server answered {code} (temporary).")
            else:
                print(f"The server answered {code}. Not retrying.")
                return None
        if attempt < retries:
            time.sleep(2 * attempt)  # wait longer after each failure
    return None


def parse_books(soup):
    """Extract title, price and rating from each book. Returns (books, skipped)."""
    books, skipped = [], 0
    for card in soup.find_all("article", class_="product_pod"):
        heading = card.find("h3")
        link = heading.find("a") if heading else None
        price = card.find("p", class_="price_color")
        rating = card.find("p", class_="star-rating")
        if not (link and link.get("title") and price and rating):
            skipped += 1  # the layout is not what we expected: count it, do not crash
            continue
        words = [c for c in rating.get("class", []) if c != "star-rating"]
        books.append({
            "title": link["title"],
            "price": price.get_text(strip=True),
            "rating": words[0] if words else "",
        })
    return books, skipped


def main():
    # Step 1: does the page load?
    response = fetch_page(URL)
    if response is None:
        print("Could not load the page.")
        return 1
    print("Status:", response.status_code)
    print("Page size:", len(response.content), "bytes")

    # Step 2: parse the HTML
    soup = BeautifulSoup(response.content, "html.parser")
    books, skipped = parse_books(soup)
    print(f"Found {len(books)} books on this page ({skipped} skipped)")
    for book in books[:5]:
        print(f"{book['title']}: {book['price']} (rating: {book['rating']})")

    # Step 3: save to CSV
    OUTPUT.parent.mkdir(exist_ok=True)
    try:
        with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["title", "price", "rating"])
            writer.writeheader()
            writer.writerows(books)
    except OSError:
        print("Could not save the CSV. Is it open in Excel? Close it and try again.")
        return 1
    print(f"Saved {len(books)} books to {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())