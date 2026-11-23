# Job Trend Scraper (practice version)

A command-line tool that collects listings from a public web page, extracts structured fields and saves them to a CSV. It is the first step toward a weekly "what skills are employers asking for" report for HR teams.

## Why the practice target is quotes.toscrape.com
Live job boards usually block scrapers or forbid them in their terms. quotes.toscrape.com is a site made for practising, so this repo scrapes it. A quote stands in for a job listing:

| Practice site | Real job board |
|---|---|
| Quote text | Job title and description |
| Author | Company |
| Tags | Skills or category |
| Author page link | Link to the listing |
| Page number | Page of search results |

## What it does
- Reads the site's `robots.txt` first and stops if a page is not allowed
- Fetches up to 10 pages with a 1-second pause, following the "Next" link
- Extracts six fields per listing: quote, author, tags, author link, page, date scraped
- Counts anything it had to skip, so a changed layout is noticed
- Saves a CSV that opens correctly in Excel, and prints the most common tags

## Setup
```bash
pip install requests beautifulsoup4
```

## Run
```bash
python week5/job-trend-scraper/scraper.py
python week5/job-trend-scraper/scraper.py --pages 1
```

## Example output
```
Page 1: https://quotes.toscrape.com/

Collected 10 listings (0 skipped because a field was missing).
Most common tags (the 'skills in demand' idea):
  inspirational    3
  life             2
  humor            2
  change           1
  deep-thoughts    1
Most listed authors (the 'top employers' idea):
  Albert Einstein           3
  J.K. Rowling              1
  Jane Austen               1

#Example 2
Page 1: https://quotes.toscrape.com/
Page 2: https://quotes.toscrape.com/page/2/
Page 3: https://quotes.toscrape.com/page/3/
Page 4: https://quotes.toscrape.com/page/4/
Page 5: https://quotes.toscrape.com/page/5/
Page 6: https://quotes.toscrape.com/page/6/
Page 7: https://quotes.toscrape.com/page/7/
Page 8: https://quotes.toscrape.com/page/8/
Page 9: https://quotes.toscrape.com/page/9/
Page 10: https://quotes.toscrape.com/page/10/

Collected 100 listings (0 skipped because a field was missing).
Most common tags (the 'skills in demand' idea):
  love             14
  inspirational    13
  life             13
  humor            12
  books            11
Most listed authors (the 'top employers' idea):
  Albert Einstein           10
  J.K. Rowling              9
  Marilyn Monroe            7
```

## Adapting it for a live jobs board
DRAFT: rewrite in your own words.
1. **Ask what access the client has.** An official API, a data export, an email alert feed or a partner agreement is always better than scraping.
2. **Read the board's terms and `robots.txt`,** and get the client's written confirmation that they may collect the data this way. If the board forbids it, stop.
3. **Inspect one listing in the browser** and find the title, company, location, salary, skills, posted date and link. Replace the selectors in `parse_quotes`.
4. **Check that the listings are in the page source.** If a site loads them with JavaScript, this method will not see them, and I would go back to the client about an API.
5. **Keep the politeness rules:** a pause, a page cap, an honest User-Agent, one site only.
6. **Collect only what the report needs,** and drop recruiter names, emails and phone numbers.
7. **Clean the data:** remove duplicates, put salaries in one format (KES per month), and count skills per week so the HR team sees trends.
8. **Keep any login out of the code,** using a `.env` file. Check that the board allows automated use of an account.
9. **Watch for breakage.** The skipped-listings count warns me when the layout changes.

## Ethical and legal checks before scraping a real site
- Does the site's **terms of service** allow automated collection? Terms can forbid it even where `robots.txt` does not.
- Does `robots.txt` allow the pages I need?
- Is there an **API or data export** I should use instead?
- Does the data include **personal data** (names, emails, phone numbers)? The Data Protection Act 2019 regulates how it may be collected and used, so I avoid it, and ask a lawyer or the Office of the Data Protection Commissioner if unsure.
- Am I behind a **login or paywall**, or working around a block? I would not do that without written permission.
- Will my traffic **harm the site**? I keep it slow and small.
- Who owns the data, and what may the client do with it? Listings may be protected by **copyright** or database rights.

## Limits
- It works only on this practice site. Every real site needs its own selectors.
- It sees only what is in the page source, so it cannot read pages built by JavaScript.
- Websites change, so a weekly run needs maintenance.
- It does not clean salaries or detect duplicate postings yet.

## Price
- **Setup:** KES 20,000 one-off. Includes the terms and robots.txt check, a scraper for up to 2 job sources the client has the right to use, a clean weekly report template, scheduling, and a one-hour handover.
- **Monthly retainer:** KES 6,000. Includes the weekly run and the report emailed every Monday, fixes when a source changes its layout (up to 2 hours a month), and support within 2 working days. Not included: new sources, salary benchmarking and anything needing a login.