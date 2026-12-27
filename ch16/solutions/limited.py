"""Give the supported portion of a compound answer.
Book: Chapter 16, section 16.4
Run: python ch16/solutions/limited.py
"""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from ch16.lesson import context, read

rows = context(read(root / "ch15/evidence.json"), "buyer", "v1")
orders = {p["order"] for p, s in rows}
assert orders == {"O1"}
refs = " ".join(f'[{p["id"]}]' for p, s in rows)
print(f"Check {orders.pop()} {refs}.")
print("Coverage is unknown. Obtain dated available inventory and demand over the pause.")
