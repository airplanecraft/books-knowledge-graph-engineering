"""Check how an intermediate node changes an order explanation.
Book: Chapter 14, section 14.2
Run: python ch14/solutions/intermediate.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import BASIC, NODES, answer

nodes = dict(NODES, M1={"RestrictedDirectory"})
paths, orders = answer(BASIC | {"Annex"}, nodes)
assert paths == [("A", "P7", "M2", "O1")] and orders == ["O1"]
print(paths, orders)
