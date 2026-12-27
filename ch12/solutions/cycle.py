"""Try a cycle without changing the graph.
Book: Chapter 12, section 12.2
Run: python ch12/solutions/cycle.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import adjacency, paths, reach, rows

edges = [tuple(r.values()) for r in rows("edges.csv")]
graph = adjacency(edges + [("T1", "M1", "component_of", "P7")])
print(sorted(reach(graph, "A") & {"O1", "O2"}))
for limit in (2, 3):
    print(limit, list(paths(graph, "A", "O1", limit)))
print("Each route rejects a head already present in its own node sequence.")
