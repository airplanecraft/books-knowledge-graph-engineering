"""Repeat the versioned lookup after one source retracts its report.
Book: Chapter 10, section 10.4
Run: python ch10/solutions/source.py
"""
import csv
from pathlib import Path

with (Path(__file__).parents[1] / "mapping.csv").open() as stream:
    for row in csv.DictReader(stream):
        if row["key"] == "C":
            print(row["version"], row["canonical"], "M8", row["key"])
