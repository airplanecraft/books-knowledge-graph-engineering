"""Compare incoming offer counts for two populations.
Book: Chapter 17, section 17.4
Run: python ch17/solutions/fanout.py
"""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import workload

rows = workload()
counts = Counter(row["p"] for row in rows)
popular = max(counts, key=lambda part: (counts[part], -part))
print("rare", 0, counts[0], "popular", popular, counts[popular])
assert counts[popular] > counts[0]
