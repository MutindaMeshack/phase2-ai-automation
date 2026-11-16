r"""
Document Sorter
---------------
Sorts the loose files in one folder into subfolders by file type and records
every move in sort_log.txt (timestamp, original path, new path).

    Contracts        .docx .doc
    Evidence         .jpg .jpeg .png
    Filings          .pdf
    Correspondence   .txt .eml
    Other            everything else

Usage:
    python week5/document-sorter/sorter.py "C:\path\to\folder"           preview only, nothing is moved
    python week5/document-sorter/sorter.py "C:\path\to\folder" --apply   move the files (asks first)
    Add --yes to skip the question.

Files are never overwritten: a name that already exists becomes "name (2).ext".
Subfolders are left alone. Everything runs on this computer: nothing is uploaded.
"""

import argparse
import os
import shutil
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "Contracts": {".docx", ".doc"},
    "Evidence": {".jpg", ".jpeg", ".png"},
    "Filings": {".pdf"},
    "Correspondence": {".txt", ".eml"},
}
OTHER = "Other"
LOG_NAME = "sort_log.txt"
SKIP_NAMES = {LOG_NAME, "desktop.ini", "thumbs.db", ".ds_store"}  # compared in lower case


def stamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def category_for(path):
    extension = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return OTHER


def is_protected(folder):
    """True for a drive root, the home folder, or a Windows system folder."""
    if folder.parent == folder:
        return True
    if folder == Path.home().resolve():
        return True
    for variable in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)"):
        value = os.environ.get(variable)
        if value:
            system_folder = Path(value).resolve()
            if folder == system_folder or system_folder in folder.parents:
                return True
    return False


def plan_moves(folder):
    """List (source, destination, category) for every loose file that should be sorted."""
    this_script = Path(__file__).resolve()
    plan = []
    for item in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        name = item.name
        if item.is_symlink() or not item.is_file():
            continue
        if name.lower() in SKIP_NAMES or name.startswith((".", "~$")):
            continue
        if item.resolve() == this_script:
            continue
        category = category_for(item)
        plan.append((item, folder / category / name, category))
    return plan


def unique_path(destination):
    """Return the destination, or 'name (2).ext', 'name (3).ext'... if it is taken."""
    if not destination.exists():
        return destination
    number = 2
    while True:
        candidate = destination.with_name(f"{destination.stem} ({number}){destination.suffix}")
        if not candidate.exists():
            return candidate
        number += 1


def show_preview(plan):
    counts = {}
    for source, _, category in plan:
        counts[category] = counts.get(category, 0) + 1
        print(f"  {source.name}  ->  {category}/")
    print("\nSummary:")
    for category in list(CATEGORIES) + [OTHER]:
        print(f"  {category:<15} {counts.get(category, 0)}")
    print(f"  {'Total':<15} {len(plan)}")


def apply_moves(folder, plan):
    """Move the files and log each one. Returns (moved, failed), or None if the log cannot be written."""
    try:
        log = open(folder / LOG_NAME, "a", encoding="utf-8")
    except OSError:
        print(f"Could not open {LOG_NAME} for writing, so nothing was moved. Is the folder read-only?")
        return None

    moved = failed = 0
    with log:
        log.write(f"{stamp()} | RUN START | {folder}\n")
        for source, destination, _ in plan:
            try:
                destination.parent.mkdir(exist_ok=True)
                final = unique_path(destination)
                shutil.move(str(source), str(final))
            except OSError as err:
                failed += 1
                log.write(f"{stamp()} | FAILED | {source} | {type(err).__name__}\n")
                print(f"  FAILED: {source.name} ({type(err).__name__}). Is it open in another program?")
            else:
                moved += 1
                log.write(f"{stamp()} | MOVED | {source} -> {final}\n")
                note = "  (renamed: that name was already taken)" if final.name != destination.name else ""
                print(f"  Moved: {source.name} -> {final.parent.name}/{final.name}{note}")
            log.flush()
        log.write(f"{stamp()} | RUN END | moved {moved}, failed {failed}\n")
    return moved, failed


def main():
    parser = argparse.ArgumentParser(description="Sort the loose files in a folder into subfolders by type.")
    parser.add_argument("folder", nargs="?", help="the folder to sort")
    parser.add_argument("--apply", action="store_true", help="move the files (the default is a preview only)")
    parser.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    args = parser.parse_args()

    raw = args.folder or input("Folder to sort: ")
    folder = Path(raw.strip().strip('"')).expanduser().resolve()

    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return 1
    if is_protected(folder):
        print("That folder is protected (a drive root, your home folder or a Windows folder). Choose a smaller folder.")
        return 1

    try:
        plan = plan_moves(folder)
    except OSError as err:
        print(f"Could not read the folder ({type(err).__name__}).")
        return 1

    if not plan:
        print("Nothing to sort: no loose files found.")
        return 0

    print(f"Folder: {folder}\n")
    show_preview(plan)

    if not args.apply:
        print("\nPreview only. Nothing was moved. Add --apply to move the files.")
        return 0

    if not args.yes:
        answer = input(f"\nMove {len(plan)} files? Type yes to continue: ").strip().lower()
        if answer != "yes":
            print("Cancelled. Nothing was moved.")
            return 0

    print()
    result = apply_moves(folder, plan)
    if result is None:
        return 1
    moved, failed = result
    print(f"\nDone: {moved} moved, {failed} failed. Log: {folder / LOG_NAME}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())