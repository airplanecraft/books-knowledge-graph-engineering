"""Answer after one assertion is withdrawn.
Book: Chapter 16, section 16.4
Run: python ch16/solutions/withdraw.py
"""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from ch16.lesson import answer, context, read

rows = context(read(root / "ch15/evidence.json"), "buyer", "v1", {"F2"})
reply = answer(rows)
assert [p["id"] for p, s in rows] == ["R1"]
assert "[R1]" in reply and "[R2]" not in reply
print(reply)
