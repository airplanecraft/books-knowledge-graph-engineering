"""Identify remaining evidence after withdrawing the other assertion.
Book: Chapter 15, section 15.4
Run: python ch15/solutions/withdraw.py
"""
import json
from pathlib import Path

data = json.loads((Path(__file__).resolve().parents[1] / "evidence.json").read_text())
valid = [path for path in data["paths"] if path["assertion"] != "F2"]
assert len(valid) == 1 and valid[0]["id"] == "R1"
print(valid[0]["edges"], valid[0]["order"], data["snippets"][valid[0]["snippet"]]["text"])
remaining = [path for path in valid if path["assertion"] != "F1"]
assert not remaining
print("After both withdrawals: 0 supported paths, 0 review orders")
