"""Check the dates example.
Book: Chapter 9, section 9.1
Run: python ch09/solutions/dates.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import disagreements, read_rows

rows = read_rows("claims.csv")
rows[1].update(start="2026-04-04", end="2026-04-05")
assert list(disagreements(rows)) == []
print("adjacent intervals | 0 pairs")
rows[0]["end"] = "2026-04-05"
assert list(disagreements(rows)) == [["Review91", "Review92"]]
print("shared April 4 | 1 pair")
