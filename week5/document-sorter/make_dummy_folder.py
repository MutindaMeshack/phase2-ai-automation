"""
Creates a dummy folder of FICTIONAL law firm files to test the sorter on.

Usage:
    python week5/document-sorter/make_dummy_folder.py
Creates week5/document-sorter/dummy_firm_docs. Delete that folder first to make a fresh one.
"""

from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "dummy_firm_docs"

LOOSE_FILES = [
    "scan001.pdf",
    "scan002.pdf",
    "Court_filing_2026_044.pdf",
    "IMG_4827.jpg",
    "IMG_4828.JPG",
    "evidence_photo.png",
    "Contract_FINAL_v3.docx",
    "Lease_draft.doc",
    "Signed Contract (client A).DOCX",
    "email_printout.txt",
    "client_message.eml",
    "notes.xlsx",
    "invoice_scan.tiff",
    "README_no_extension",
    "~$Contract_FINAL_v3.docx",  # Word's temporary lock file: the sorter must skip it
    ".hidden_note.txt",          # a hidden file: the sorter must skip it
]

if FOLDER.exists():
    print(f"{FOLDER} already exists. Delete it first:")
    print(r"Remove-Item week5/document-sorter/dummy_firm_docs -Recurse")
    raise SystemExit(1)

FOLDER.mkdir()
for name in LOOSE_FILES:
    (FOLDER / name).write_text(f"Fictional test file: {name}\n", encoding="utf-8")

# A subfolder that already holds a file with the same name as a loose file (name clash test)
(FOLDER / "Filings").mkdir()
(FOLDER / "Filings" / "scan001.pdf").write_text("Already sorted earlier\n", encoding="utf-8")

# An unrelated subfolder that must be left untouched
(FOLDER / "2025_archive").mkdir()
(FOLDER / "2025_archive" / "old_contract.docx").write_text("Old file\n", encoding="utf-8")

print(f"Created {FOLDER} with {len(LOOSE_FILES)} loose files and 2 subfolders.")