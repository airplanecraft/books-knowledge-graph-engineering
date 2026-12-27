"""Replay after registering P8 without a supplier unit confirmation.
Book: Chapter 6, section 6.4
Run: python ch06/solutions/late.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import classify, read_rows, reconcile

accepted, held = classify(read_rows(), {"P7", "P8"}, {})
reconcile(accepted, held)
assert [row["id"] for row in held] == ["S2"]
print("accepted", *(row["id"] for row in accepted))
print("held", *(row["id"] for row in held))
