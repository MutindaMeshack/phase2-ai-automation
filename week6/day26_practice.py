"""
Day 26 practice: read a PDF, build a Word report, and index a folder of PDFs.

Usage:
    python week6/day26_practice.py

Put a few non-sensitive PDFs in week6/practice_pdfs/ to try the folder index.
"""

import csv
from datetime import date
from pathlib import Path

import pypdf  # noqa: F401  (checks the install)
from docx import Document
from pypdf import PdfReader
from pypdf.errors import PdfReadError

BASE = Path(__file__).resolve().parent
SAMPLE_PDF = BASE / "pdf-qa" / "sample_contract.pdf"
PDF_FOLDER = BASE / "practice_pdfs"
OUT = BASE / "practice_output"


def page_text(page):
    """Text of one page. Empty string for scanned pages or pages that fail to read."""
    try:
        return (page.extract_text() or "").strip()
    except Exception:  # pypdf can raise many kinds of errors on odd files
        return ""


def step_extract():
    print("\n--- Extract text from a PDF ---")
    if not SAMPLE_PDF.exists():
        print("Run week6/pdf-qa/make_sample_pdf.py first.")
        return
    reader = PdfReader(SAMPLE_PDF)
    texts = [page_text(p) for p in reader.pages]
    print(f"Pages: {len(reader.pages)}  (with text: {sum(1 for t in texts if t)})")
    print("First 300 characters:")
    print("\n".join(texts)[:300])


def step_word_report():
    print("\n--- Build a Word report ---")
    rows = [("Maize flour", 420, 336000), ("Rice", 180, 324000), ("Cooking oil", 210, 187000)]
    total = sum(r[2] for r in rows)  # worked out from the data, not typed in by hand

    doc = Document()
    doc.add_heading("Monthly Sales Report", 0)
    doc.add_paragraph(f"Prepared by: Sample Stores | Date: {date.today()}")
    doc.add_heading("Summary", level=1)
    doc.add_paragraph(f"Total sales: KES {total:,}.")
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    for cell, label in zip(table.rows[0].cells, ("Product", "Units", "Revenue (KES)")):
        cell.text = label
    for product, units, revenue in rows:
        cells = table.add_row().cells
        cells[0].text, cells[1].text, cells[2].text = product, str(units), f"{revenue:,}"

    path = OUT / "sample_report.docx"
    try:
        doc.save(path)
    except PermissionError:
        print("Could not save the report. Is it open in Word? Close it and try again.")
        return
    print(f"Saved {path.name}")


def neutral(value):
    """Stop text starting with = + - @ from running as a formula in Excel."""
    return "'" + value if value.startswith(("=", "+", "-", "@")) else value


def step_index():
    print("\n--- Index a folder of PDFs ---")
    files = sorted(p for p in PDF_FOLDER.iterdir() if p.suffix.lower() == ".pdf")
    if not files:
        print(f"No PDFs found. Put a few non-sensitive PDFs in {PDF_FOLDER.name}/ and run again.")
        return
    results = []
    for path in files:
        try:
            reader = PdfReader(path)
            if reader.is_encrypted:
                results.append({"file": path.name, "pages": "", "chars": "", "preview": "", "status": "password protected"})
                continue
            text = " ".join(" ".join(page_text(p) for p in reader.pages).split())
            results.append({
                "file": path.name,
                "pages": len(reader.pages),
                "chars": len(text),
                "preview": neutral(text[:100]),
                "status": "ok" if text else "no text (scanned?)",
            })
        except (PdfReadError, OSError):
            results.append({"file": path.name, "pages": "", "chars": "", "preview": "", "status": "unreadable"})

    csv_path = OUT / "pdf_index.csv"
    try:
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["file", "pages", "chars", "preview", "status"])
            writer.writeheader()
            writer.writerows(results)
    except OSError:
        print("Could not save the CSV. Is it open in Excel? Close it and try again.")
        return
    print(f"Indexed {len(results)} PDF(s) into {csv_path.name}")
    for r in results:
        print(f"  {r['file']}: {r['status']}")


def main():
    try:
        OUT.mkdir(parents=True, exist_ok=True)
        PDF_FOLDER.mkdir(parents=True, exist_ok=True)
    except OSError:
        print("Could not create the practice folders.")
        return 1
    print("Libraries ready")
    step_extract()
    step_word_report()
    step_index()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())