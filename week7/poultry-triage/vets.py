"""Optional list of vets and agrovets, read from vets.csv (name, area, phone).

The file starts empty on purpose. Nobody should type in a number that has not
been checked. While the list is empty the app shows a general message instead.
"""
import csv
import re
from pathlib import Path

VETS_FILE = Path(__file__).parent / "vets.csv"
MAX_VETS = 20
PHONE_OK = re.compile(r"^[0-9+()\- ]{7,20}$")


def load_vets(path=None) -> list:
    path = Path(path) if path else VETS_FILE
    try:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
    except FileNotFoundError:
        return []
    vets = []
    for row in rows:
        name = (row.get("name") or "").strip()[:80]
        area = (row.get("area") or "").strip()[:80]
        phone = (row.get("phone") or "").strip()
        if name and PHONE_OK.match(phone):
            vets.append({"name": name, "area": area, "phone": phone})
    return vets[:MAX_VETS]