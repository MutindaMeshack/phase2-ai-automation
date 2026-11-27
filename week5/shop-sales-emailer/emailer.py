"""
Shop Daily Sales Email
----------------------
Reads sales.csv and stock.csv, works out four numbers (total revenue,
transactions, top-selling item, items below restock level) and builds a
formatted HTML email.

By default it only writes preview.html. Add --send to really send it by Gmail.

Usage:
    python week5/shop-sales-emailer/emailer.py                 preview today
    python week5/shop-sales-emailer/emailer.py --date 2026-11-27
    python week5/shop-sales-emailer/emailer.py --send          send to REPORT_TO
    python week5/shop-sales-emailer/emailer.py --send --to me@gmail.com

Credentials come from .env: GMAIL_ADDRESS, GMAIL_APP_PASSWORD, REPORT_TO.
"""

import argparse
import csv
import html
import logging
import os
import smtplib
import ssl
from collections import defaultdict
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
SALES_FILE = BASE / "sales.csv"
STOCK_FILE = BASE / "stock.csv"
PREVIEW_FILE = BASE / "preview.html"
LOG_FILE = BASE / "email_log.txt"
SHOP_NAME = "Sample General Store"  # fictional


def read_sales(path, day):
    """Return (sales for that day, number of unreadable rows)."""
    sales, skipped = [], 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            row_date = (row.get("date") or "").strip()
            if row_date != day:
                try:
                    date.fromisoformat(row_date)  # a real date for another day: ignore
                except ValueError:
                    skipped += 1  # not a date at all: count it, do not hide it
                continue
            try:
                item = row["item"].strip()
                quantity = int(row["quantity"])
                price = float(row["price"])
            except (KeyError, ValueError, AttributeError):
                skipped += 1
                continue
            if not item or quantity <= 0 or price < 0:
                skipped += 1
                continue
            sales.append({"item": item, "quantity": quantity, "price": price})
    return sales, skipped


def read_stock(path):
    """Return {item: (stock_at_start, restock_level)}."""
    stock = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            try:
                stock[row["item"].strip()] = (int(row["stock_at_start"]), int(row["restock_level"]))
            except (KeyError, ValueError, AttributeError):
                continue
    return stock


def summarise(sales, stock, skipped):
    revenue = sum(s["quantity"] * s["price"] for s in sales)
    sold = defaultdict(int)
    for s in sales:
        sold[s["item"]] += s["quantity"]

    top = None
    if sold:
        top_item = max(sold, key=sold.get)  # on a tie, the first one wins
        top = (top_item, sold[top_item])

    low = []
    for item, (start, level) in stock.items():
        remaining = start - sold.get(item, 0)
        if remaining <= level:
            low.append({"item": item, "remaining": remaining, "level": level})
    low.sort(key=lambda x: x["remaining"])

    return {
        "revenue": revenue,
        "transactions": len(sales),
        "top": top,
        "low": low,
        "skipped": skipped,
        "unknown": sorted(set(sold) - set(stock)),  # sold but not in stock.csv
    }


def build_report(s, day):
    """Return (plain_text, html_body)."""
    revenue = f"KES {s['revenue']:,.2f}"
    top = f"{s['top'][0]} ({s['top'][1]} sold)" if s["top"] else "No sales recorded"

    plain = [
        f"{SHOP_NAME}: sales summary for {day}",
        "",
        f"Total revenue: {revenue}",
        f"Transactions: {s['transactions']}",
        f"Top-selling item: {top}",
        "",
    ]
    if s["low"]:
        plain.append("RESTOCK NEEDED:")
        plain += [f"- {x['item']}: {x['remaining']} left (restock level {x['level']})" for x in s["low"]]
    else:
        plain.append("Stock: all items are above their restock levels.")
    if s["skipped"]:
        plain += ["", f"Note: {s['skipped']} row(s) in the sales file could not be read and were left out."]

    cell = "padding:8px 12px;border:1px solid #cccccc;"
    rows = [("Total revenue", revenue), ("Transactions", str(s["transactions"])), ("Top-selling item", top)]
    table = "".join(
        f'<tr><td style="{cell}background:#f3f6fa;"><b>{html.escape(k)}</b></td>'
        f'<td style="{cell}">{html.escape(v)}</td></tr>'
        for k, v in rows
    )
    if s["low"]:
        items = "".join(
            f"<li>{html.escape(x['item'])}: <b>{x['remaining']}</b> left (restock level {x['level']})</li>"
            for x in s["low"]
        )
        stock_html = f'<h3 style="color:#b00020;">Restock needed</h3><ul>{items}</ul>'
    else:
        stock_html = '<h3 style="color:#2e7d32;">Stock OK</h3><p>All items are above their restock levels.</p>'
    note = ""
    if s["skipped"]:
        note = (f'<p style="color:#666666;">Note: {s["skipped"]} row(s) in the sales file '
                "could not be read and were left out.</p>")

    html_body = (
        '<html><body style="font-family: Arial, sans-serif;">'
        f'<h2 style="color:#1F4E79;">{html.escape(SHOP_NAME)}: sales summary for {html.escape(day)}</h2>'
        f'<table style="border-collapse:collapse;">{table}</table>'
        f"{stock_html}{note}</body></html>"
    )
    return "\n".join(plain), html_body


def send_email(sender, password, to, subject, plain, html_body):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to
    msg.attach(MIMEText(plain, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))  # the last part is preferred
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=30) as server:
        server.login(sender, password)
        server.send_message(msg)


def main():
    cli = argparse.ArgumentParser(description="Build (and optionally send) the daily sales email.")
    cli.add_argument("--date", default=date.today().isoformat(), help="day to report, YYYY-MM-DD (default today)")
    cli.add_argument("--send", action="store_true", help="really send the email (default: preview only)")
    cli.add_argument("--to", help="recipient (default: REPORT_TO from .env)")
    args = cli.parse_args()

    try:
        date.fromisoformat(args.date)
    except ValueError:
        print("--date must look like 2026-11-27.")
        return 1

    load_dotenv()
    logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format="%(asctime)s | %(message)s")

    try:
        sales, skipped = read_sales(SALES_FILE, args.date)
        stock = read_stock(STOCK_FILE)
    except FileNotFoundError as e:
        print(f"Missing file: {e.filename}")
        logging.error("FAILED - missing data file")
        return 1

    summary = summarise(sales, stock, skipped)
    if summary["unknown"]:
        print("Warning: sold but not in stock.csv (no restock check):", ", ".join(summary["unknown"]))

    plain, html_body = build_report(summary, args.date)
    print(plain)

    try:
        PREVIEW_FILE.write_text(html_body, encoding="utf-8")
    except OSError:
        print("Could not write preview.html.")
        return 1

    if not args.send:
        print(f"\nPreview only. Open {PREVIEW_FILE.name} in your browser. Add --send to email it.")
        return 0

    sender = os.getenv("GMAIL_ADDRESS")
    password = (os.getenv("GMAIL_APP_PASSWORD") or "").replace(" ", "")
    to = args.to or os.getenv("REPORT_TO")
    missing = [n for n, v in [("GMAIL_ADDRESS", sender), ("GMAIL_APP_PASSWORD", password),
                              ("REPORT_TO (or --to)", to)] if not v]
    if missing:
        print("Missing in .env:", ", ".join(missing))
        logging.error("FAILED - missing settings")
        return 1

    try:
        send_email(sender, password, to, f"Daily sales summary - {args.date}", plain, html_body)
    except smtplib.SMTPAuthenticationError:
        print("Gmail rejected the login. Check GMAIL_ADDRESS and the App Password.")
        logging.error("FAILED - login rejected")
        return 1
    except (smtplib.SMTPException, OSError):
        print("Could not send the email. Check your internet and try again.")
        logging.error("FAILED - could not send")
        return 1

    print(f"\nSent to {to}")
    logging.info(f"OK - report for {args.date} sent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())