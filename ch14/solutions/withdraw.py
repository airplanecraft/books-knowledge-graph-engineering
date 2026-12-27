"""Replay a past exposure question after the identity crosswalk is withdrawn.
Book: Chapter 14, section 14.4
Run: python ch14/solutions/withdraw.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import BASIC, Grant, lookup

cache = {}
policies = {"reviewer": Grant(5, BASIC)}
before = lookup("reviewer", policies, cache)
policies["reviewer"] = Grant(6, BASIC - {"Mapping"})
after = lookup("reviewer", policies, cache)
assert before[1][1] == ["O1"] and after == ("miss", ([], []))
print(before, after)
