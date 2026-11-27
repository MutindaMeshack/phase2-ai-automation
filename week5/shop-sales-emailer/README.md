# Shop Daily Sales Email

A script that reads a shop's sales CSV every evening and emails the owner a short report: total revenue, number of transactions, top-selling item and a restock warning.

## The problem
A shop owner wants to see how the day went without opening a spreadsheet. His cashier already records sales in a CSV, so the script reads that file and emails a summary.

## What it does
- Reads `sales.csv` and `stock.csv`
- Calculates four numbers (definitions below)
- Builds an HTML email with a plain-text fallback
- Shows a preview by default, and only sends with `--send`
- Counts rows it couldn't read and tells the owner in the email
- Keeps the Gmail address and App Password in `.env`, never in code

## How the numbers are defined
- **Transactions:** one row in the sales file is one transaction
- **Top-selling item:** the item with the most units sold that day
- **Restock flag:** stock at the start of the day minus today's sales, at or below the restock level

## Setup
1. Turn on 2-Step Verification on the sending Gmail account and create an App Password
2. Add to `.env` (see `.env.example`):
```
GMAIL_ADDRESS=your_address_here
GMAIL_APP_PASSWORD=your_app_password_here
REPORT_TO=where_to_send_the_report
```

## Run
```bash
python week5/shop-sales-emailer/emailer.py            # preview only
python week5/shop-sales-emailer/emailer.py --send     # really send
python week5/shop-sales-emailer/emailer.py --date 2026-11-27
```

## Example output
```
Sample General Store: sales summary for 2026-11-27

Total revenue: KES 15,820.00
Transactions: 12
Top-selling item: Milk 500ml (35 sold)

RESTOCK NEEDED:
- Bread 400g: 6 left (restock level 8)
- Maize flour 2kg: 8 left (restock level 10)

Sent to mulof...@gmail.com
```
[Shop Sales Email](image.png)

## Scheduling
There are two ways to run it every evening:

1. **`scheduler.py` (used here):** a loop that waits until 18:00 and then runs the emailer. It's simple, but it only works while the terminal stays open and the computer is awake. Restarting the computer stops it.

I tested the scheduler by setting a time a few minutes ahead and confirming the email arrived and the log showed the job finished.

## Limits
- It only reads the CSV layout shown here, so a real shop's file needs matching first
- Sales and stock data is fictional in this repo
- It sends once per run. Scheduling is separate (below).
- Gmail App Passwords can be revoked, and then sending stops until a new one is set
- Stock figures are only as accurate as the starting stock the owner provides


## Price
- **Setup:** KES 8,000 one-off. Includes matching the shop's real sales file, setting restock levels, a sender Gmail account set up with an App Password, test emails, scheduling on the shop's computer, and a 30-minute handover.
- **Monthly retainer:** KES 2,000. Includes checking the daily emails arrive, fixes when the file format or Gmail login changes (up to 1 hour a month), and support within 2 working days. Not included: new reports or metrics, hardware or internet problems, and cloud hosting (quoted separately if wanted).