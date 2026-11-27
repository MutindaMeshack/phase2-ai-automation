"""
Creates a fictional invoices.xlsx for testing the invoice reminder tool.
Dates are relative to today, so the sheet always has overdue invoices.

Usage:
    python week5/invoice-reminders/make_sample_invoices.py
"""

from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

OUT = Path(__file__).resolve().parent / "invoices.xlsx"
today = date.today()


def ago(days):
    return today - timedelta(days=days)


rows = [
    ("Wanjiku Hardware", 45000, ago(3), "no"),                    # gentle reminder
    ("Otieno Supplies", 12500, ago(14), "No"),                    # firmer reminder
    ("Kamau Stores", 80000, ago(45), "no"),                       # final reminder
    ("Achieng Salon", 6500, ago(10), "yes"),                      # paid: skip
    ("Mwangi Tailors", 18000, today + timedelta(days=5), "no"),   # not due yet
    ("Njeri Cafe", 9200, today, "no"),                            # due today: not overdue
    ("Hassan Traders", "KES 22,000", ago(20).strftime("%d/%m/%Y"), "no"),  # text amount and date
    ("Mutua Garage", 15000, ago(8), ""),                          # Paid is blank: flag, do not guess
    ("Faith Boutique", 7000, "next week", "no"),                  # unreadable date: flag
    ("Odhiambo & Sons", 30000, ago(2), "No"),                     # symbol in the name
    ('Njoroge/Sons: "Ltd"', 5000, ago(5), "no"),                  # characters not allowed in file names
]

wb = Workbook()
ws = wb.active
ws.title = "Invoices"
ws.append(["Client Name", "Invoice Amount", "Due Date", "Paid"])
for row in rows:
    ws.append(list(row))
for c in ws["C"][1:]:
    if isinstance(c.value, date):
        c.number_format = "yyyy-mm-dd"

try:
    wb.save(OUT)
except PermissionError:
    print("Could not save invoices.xlsx. Is it open in Excel? Close it and try again.")
else:
    print(f"Created {OUT.name} with {len(rows)} fictional invoices.")