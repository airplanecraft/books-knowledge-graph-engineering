"""Compare two acceptance thresholds on held-out facility pairs.
Book: Chapter 10, section 10.3
Run: python ch10/solutions/cost.py
"""
from pathlib import Path
import csv

with Path(__file__).parents[1].joinpath("held-out.csv").open() as source:
    pairs = list(csv.DictReader(source))
for cutoff in (4, 5):
    fp = sum(int(p["points"]) >= cutoff and p["same"] == "no" for p in pairs)
    fn = sum(int(p["points"]) < cutoff and p["same"] == "yes" for p in pairs)
    print(f"cutoff={cutoff} FP={fp} FN={fn} cost={4*fp+fn} cost_at_five_per_miss={4*fp+5*fn}")
