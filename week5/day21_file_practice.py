"""
File automation practice (Day 21)
---------------------------------
Core file operations, a bulk rename with a dry run, and a monthly report backup.
Everything happens inside week5/practice_sandbox, which this script deletes and
re-creates every time. Nothing outside that folder is touched.

Usage:
    python week5/day21_file_practice.py
Set DRY_RUN = False below to apply the changes inside the sandbox.
"""

import shutil
from datetime import datetime
from pathlib import Path

DRY_RUN = True  # change to False to apply the rename and the backup

SANDBOX = Path(__file__).resolve().parent / "practice_sandbox"
ORDER_NUMBER = "ORD-2026-1157"
IMAGE_TYPES = {".jpg", ".jpeg", ".png"}


def build_sandbox():
    if SANDBOX.exists():
        shutil.rmtree(SANDBOX)  # safe: SANDBOX is a fixed folder next to this script
    (SANDBOX / "photos").mkdir(parents=True)
    (SANDBOX / "reports").mkdir()
    for n in range(1, 6):
        (SANDBOX / "photos" / f"IMG_{n:04d}.jpg").write_text("fake photo")
    (SANDBOX / "photos" / "notes.txt").write_text("not a photo")
    for name in ("sales_jan.xlsx", "Sales_Feb.XLSX", "summary.docx"):
        (SANDBOX / "reports" / name).write_text("fake report")


def core_operations():
    print("--- Core operations ---")
    photos = SANDBOX / "photos"
    print("Files in photos:", sorted(p.name for p in photos.iterdir()))
    print("notes.txt exists:", (photos / "notes.txt").exists())

    archive = SANDBOX / "archive" / str(datetime.now().year)
    archive.mkdir(parents=True, exist_ok=True)
    shutil.copy(SANDBOX / "reports" / "summary.docx", archive / "summary.docx")
    print("Copied summary.docx to", archive.relative_to(SANDBOX))
    shutil.move(str(photos / "notes.txt"), str(archive / "notes.txt"))
    print("Moved notes.txt to", archive.relative_to(SANDBOX))


def bulk_rename():
    print("\n--- Bulk rename ---")
    photos = sorted(
        p for p in (SANDBOX / "photos").iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_TYPES
    )
    for i, source in enumerate(photos, 1):
        target = source.with_name(f"{ORDER_NUMBER}_photo_{i:02d}{source.suffix.lower()}")
        if target == source:
            continue
        if target.exists():
            print(f"Skipped {source.name}: {target.name} already exists")
            continue
        print(f"{'Would rename' if DRY_RUN else 'Renamed'}: {source.name} -> {target.name}")
        if not DRY_RUN:
            source.rename(target)


def backup_reports():
    print("\n--- Monthly report backup ---")
    month_folder = SANDBOX / "archive" / datetime.now().strftime("%Y-%m")
    copied = skipped = 0
    for source in sorted((SANDBOX / "reports").iterdir()):
        if not source.is_file() or source.suffix.lower() != ".xlsx":
            continue
        target = month_folder / source.name
        if target.exists():
            skipped += 1
            print(f"Already backed up: {source.name}")
            continue
        copied += 1
        print(f"{'Would copy' if DRY_RUN else 'Copied'}: {source.name} -> {target.relative_to(SANDBOX)}")
        if not DRY_RUN:
            month_folder.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    print(f"{copied} to back up, {skipped} already there.")


def main():
    build_sandbox()
    core_operations()
    bulk_rename()
    backup_reports()
    if DRY_RUN:
        print("\nDry run complete. Set DRY_RUN = False to apply the changes inside the sandbox.")


if __name__ == "__main__":
    main()