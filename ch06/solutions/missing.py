"""Detect a missing warehouse ticket from the delivery manifest.
Book: Chapter 6, section 6.4
Run: python ch06/solutions/missing.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import classify, read_rows, reconcile

rows = [row for row in read_rows() if row["id"] != "W1"]
try:
    reconcile(*classify(rows, {"P7"}, {}))
except ValueError as exc:
    assert "('warehouse', 'W1')" in str(exc)
    print(exc)
else:
    raise AssertionError("Missing ticket escaped reconciliation")
