"""Check the boundary example.
Book: Chapter 8, section 8.1
Run: python ch08/solutions/boundary.py
"""
import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import Graph, HERE, KG, select

graph = Graph().parse(HERE / "assertions.ttl")
for month, day, expected in [(4, 1, KG.A31), (5, 1, None)]:
    claim = select(graph, KG.Shipment31, date(2026, month, day), date(2026, 4, 10))
    assert claim == expected
    print(graph.value(claim, KG.dockName) if claim else "unknown")
