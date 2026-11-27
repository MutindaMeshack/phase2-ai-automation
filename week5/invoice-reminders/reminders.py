"""
Invoice Reminder Drafter
------------------------
Reads an Excel sheet of invoices (columns: Client Name, Invoice Amount, Due Date, Paid).
For every UNPAID invoice that is PAST its due date, it writes a polite follow-up email
as a .txt file in the Outbox/ folder.

It never sends anything: a person reads each draft first.

Reminder levels (by days overdue): 1-7 gentle, 8-30 firmer, 31+ final.
Each invoice gets at most one draft per level, and existing drafts are never overwritten.

Usage:
    python week5/invoice-reminders/reminders.py
    python week5/invoice-reminders/reminders.py --dry-run        show what would be drafted
    python week5/invoice-reminders/reminders.py --file other.xlsx
    python week5/invoice-reminders/reminders.py --today 2026-12-04   pretend it is another day
"""

import argparse
import math
import re
import zipfile
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

BASE = Path(__file__).resolve().parent
DEFAULT_FILE = BASE / "invoices.xlsx"
OUTBOX = BASE / "Outbox"
RUN_LOG = BASE / "run_log.txt"

# CHANGE THESE THREE LINES for each client
BUSINESS_NAME = "Sample Business Ltd"
SENDER_NAME = "Accounts Team"
PAYMENT_DETAILS = "Please reply to this message and I will send you our payment details."

COLUMNS = ["client name", "invoice amount", "due date", "paid"]


def write_run_log(status, rows, note=""):
    """Append ONE line per run: date | time | status | rows | note."""
    now = datetime.now()
    line = f"{now:%Y-%m-%d} | {now:%H:%M:%S} | {status} | rows={rows} | {note}\n"
    try:
        with open(RUN_LOG, "a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        print("Warning: could not write run_log.txt.")


def cell(row, index):
    return row[index] if index < len(row) else None


def read_invoices(path):
    """Return the invoice rows as plain dicts. Raises ValueError for a bad sheet layout."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook.active.iter_rows(values_only=True)
        header = next(rows, None)
        if not header:
            raise ValueError("The sheet is empty.")
        names = [str(h).strip().lower() if h is not None else "" for h in header]
        missing = [c for c in COLUMNS if c not in names]
        if missing:
            raise ValueError("The sheet is missing column(s): " + ", ".join(missing))
        pos = {c: names.index(c) for c in COLUMNS}
        invoices = []
        for number, row in enumerate(rows, start=2):
            if all(c is None or str(c).strip() == "" for c in row):
                continue  # empty row
            invoices.append({
                "row": number,
                "client": cell(row, pos["client name"]),
                "amount": cell(row, pos["invoice amount"]),
                "due": cell(row, pos["due date"]),
                "paid": cell(row, pos["paid"]),
            })
    finally:
        workbook.close()
    return invoices


def parse_amount(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        amount = float(value)
    else:
        text = re.sub(r"(?i)kes|ksh|[,\s]", "", str(value or ""))
        try:
            amount = float(text)
        except ValueError:
            return None
    return amount if math.isfinite(amount) and amount > 0 else None


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):  # day first, as in Kenya
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def parse_paid(value):
    text = str(value if value is not None else "").strip().lower()
    if text in ("yes", "y", "true", "paid"):
        return True
    if text in ("no", "n", "false", "unpaid"):
        return False
    return None  # blank or unclear: never guess


def check_invoice(inv, today):
    """Return (kind, detail). kind is paid, not_due, flagged or reminder."""
    client = str(inv["client"] or "").strip()
    if not client:
        return "flagged", "the client name is empty"
    paid = parse_paid(inv["paid"])
    if paid is None:
        return "flagged", "the Paid column is not clearly yes or no"
    if paid:
        return "paid", None
    amount = parse_amount(inv["amount"])
    if amount is None:
        return "flagged", "the invoice amount could not be read"
    due = parse_date(inv["due"])
    if due is None:
        return "flagged", "the due date could not be read"
    days = (today - due).days
    if days <= 0:
        return "not_due", None
    return "reminder", {"client": client, "amount": amount, "due": due, "days": days}


def stage_for(days_overdue):
    if days_overdue <= 7:
        return 1
    if days_overdue <= 30:
        return 2
    return 3


def safe_name(text):
    cleaned = re.sub(r"[^A-Za-z0-9 _-]", "", text).strip()
    cleaned = re.sub(r"\s+", "_", cleaned)[:40]
    return cleaned or "client"


def draft_filename(item, stage):
    return f"{item['due']:%Y-%m-%d}_{safe_name(item['client'])}_KES{item['amount']:.0f}_reminder{stage}.txt"


def build_draft(item, stage):
    amount = f"KES {item['amount']:,.2f}"
    due = f"{item['due']:%d %B %Y}"
    days = item["days"]
    if stage == 1:
        subject = f"Friendly reminder: invoice of {amount} due {due}"
        opening = "I hope you are well. This is a friendly reminder that the invoice below appears to be unpaid."
    elif stage == 2:
        subject = f"Reminder: invoice of {amount} is {days} days overdue"
        opening = "I am following up on the invoice below, which is now past its due date and still shows as unpaid."
    else:
        subject = f"Final reminder: invoice of {amount} is {days} days overdue"
        opening = ("I am writing again about the invoice below, which is now well past its due date. "
                   "I would be grateful if you could settle it, or let me know when to expect payment.")
    return (
        f"Subject: {subject}\n\n"
        f"Dear {item['client']},\n\n"
        f"{opening}\n\n"
        f"    Amount due:    {amount}\n"
        f"    Due date:      {due}\n"
        f"    Days overdue:  {days}\n\n"
        f"{PAYMENT_DETAILS}\n"
        "If you have already paid, please ignore this message and accept my thanks.\n\n"
        "Kind regards,\n"
        f"{SENDER_NAME}\n"
        f"{BUSINESS_NAME}\n"
    )


def save_draft(path, text):
    """Create the file. Returns False if it already exists (never overwrites)."""
    try:
        with open(path, "x", encoding="utf-8") as f:
            f.write(text)
    except FileExistsError:
        return False
    return True


def main():
    cli = argparse.ArgumentParser(description="Draft polite reminders for unpaid, overdue invoices.")
    cli.add_argument("--file", default=str(DEFAULT_FILE), help="the invoice .xlsx file (default: invoices.xlsx here)")
    cli.add_argument("--today", default=date.today().isoformat(), help="pretend today is this date, YYYY-MM-DD")
    cli.add_argument("--dry-run", action="store_true", help="show what would be drafted, write nothing")
    args = cli.parse_args()

    try:
        today = date.fromisoformat(args.today)
    except ValueError:
        print("--today must look like 2026-12-04.")
        return 1

    path = Path(args.file)
    try:
        invoices = read_invoices(path)
    except FileNotFoundError:
        print(f"Cannot find {path.name}. Put the invoice sheet next to the script, or use --file.")
        write_run_log("error", 0, "invoice file not found")
        return 1
    except PermissionError:
        print(f"Cannot open {path.name}. If it is open in Excel, close it and try again.")
        write_run_log("error", 0, "invoice file locked")
        return 1
    except (OSError, zipfile.BadZipFile, InvalidFileException):
        print(f"{path.name} could not be read as an Excel (.xlsx) file.")
        write_run_log("error", 0, "invoice file unreadable")
        return 1
    except ValueError as e:
        print(e)
        write_run_log("error", 0, "sheet layout problem")
        return 1

    counts = {"paid": 0, "not_due": 0, "drafted": 0, "already": 0}
    flagged, to_draft = [], []
    for inv in invoices:
        kind, detail = check_invoice(inv, today)
        if kind == "flagged":
            flagged.append((inv["row"], detail))
        elif kind == "reminder":
            to_draft.append(detail)
        else:
            counts[kind] += 1

    if to_draft and not args.dry_run:
        try:
            OUTBOX.mkdir(parents=True, exist_ok=True)
        except OSError:
            print("Could not create the Outbox folder.")
            write_run_log("error", len(invoices), "could not create Outbox")
            return 1

    try:
        for item in to_draft:
            stage = stage_for(item["days"])
            draft_path = OUTBOX / draft_filename(item, stage)
            if args.dry_run:
                key = "already" if draft_path.exists() else "drafted"
            else:
                key = "drafted" if save_draft(draft_path, build_draft(item, stage)) else "already"
            counts[key] += 1
    except OSError:
        print("Could not write a draft into the Outbox folder.")
        write_run_log("error", len(invoices), f"could not write drafts ({counts['drafted']} written first)")
        return 1

    verb = "Would draft" if args.dry_run else "Drafted"
    print(f"Invoice check for {today} ({len(invoices)} rows read)")
    print(f"  Paid:                       {counts['paid']}")
    print(f"  Not yet due:                {counts['not_due']}")
    print(f"  {verb + ' (new reminders):':<27} {counts['drafted']}")
    print(f"  Already drafted earlier:    {counts['already']}")
    print(f"  Needs checking:             {len(flagged)}")
    for row_number, reason in flagged:
        print(f"      Row {row_number}: {reason}")
    if not invoices:
        print("No invoice rows were found in the sheet.")
    if counts["drafted"] and not args.dry_run:
        print(f"\nDrafts are in: {OUTBOX}")

    status = "dry-run" if args.dry_run else "success"
    write_run_log(status, len(invoices),
                  f"drafted {counts['drafted']}, already drafted {counts['already']}, needs checking {len(flagged)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())