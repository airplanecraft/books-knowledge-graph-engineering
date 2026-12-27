"""Check the last covered day for M2.
Book: Chapter 12, section 12.4
Run: python ch12/solutions/boundary.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import eligible, rows

for day in ("2026-04-30", "2026-05-01"):
    print(day, list(eligible(rows("offers.csv"), "M2", day)))
print("What quantity can the plant supply?")
