"""Add a disputed report without erasing an accepted source.
Book: Chapter 19, section 19.1
Run: python ch19/solutions/conflict.py
"""
import json
from pathlib import Path

rows = json.loads((Path(__file__).resolve().parents[1]/"data/receipts.json").read_text())
extended = rows + [["D2","Radio","Dispatch heard production resumed.","F","unconfirmed","reopened"]]
assert len({r[0] for r in extended}) == len(extended)
assert [r for r in extended if r[4] == "stops"] == [r for r in rows if r[4] == "stops"]
print("Review together", [r[0] for r in extended if r[4] == "unconfirmed"])
