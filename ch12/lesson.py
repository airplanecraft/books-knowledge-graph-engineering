"""Follow supply dependencies and screen dated offers.
Book: Chapter 12, section 12.1
Run: python lab.py run 12.1 --run demo
"""
import csv
import json
from collections import defaultdict, deque
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
DEPENDENCY = {"supplies", "component_of", "required_by"}
HUB = [(f"H{i}", node, "filed_at", "Desk") for i, node in
       enumerate(("A", "M1", "M2", "Z", "O2"), 1)]

def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))

def persist(session, edges):
    # region: seed
    query = """
    UNWIND $edges AS row
    MERGE (a:K12 {id:row[1]})
    MERGE (b:K12 {id:row[3]})
    MERGE (a)-[r:K12_EDGE {id:row[0]}]->(b)
    SET r.kind = row[2]
    """
    session.run(query, edges=edges).consume()
    # endregion

def adjacency(edges, weak=False):
    graph = defaultdict(list)
    for edge, tail, _, head in edges:
        graph[tail].append((edge, head))
        if weak:
            graph[head].append((edge, tail))
    return graph

def reach(graph, start):
    # region: queue
    seen = {start}
    queue = deque([start])
    while queue:
        for _, head in graph.get(queue.popleft(), []):
            if head not in seen:
                seen.add(head)
                queue.append(head)
    return seen
    # endregion

def paths(graph, start, goal, limit):
    queue = deque([(start, (start,), ())])
    while queue:
        tail, nodes, edges = queue.popleft()
        if tail == goal:
            yield edges
        elif len(edges) < limit:
            for edge, head in graph.get(tail, []):
                if head not in nodes:
                    queue.append((head, nodes + (head,), edges + (edge,)))

def eligible(offers, module, day):
    # region: screen
    day = date.fromisoformat(day)
    for offer in offers:
        start = date.fromisoformat(offer["start"])
        end = date.fromisoformat(offer["end"])
        if offer["module"] == module and start <= day < end:
            yield offer["offer"]
    # endregion

def run(part, folder, driver):
    base = [tuple(row.values()) for row in rows("edges.csv")]
    with driver.session(database="neo4j") as session:
        if part == 1:
            persist(session, base)
        if part == 3:
            persist(session, HUB)
        records = session.run("""
        MATCH (a:K12)-[r:K12_EDGE]->(b:K12)
        RETURN r.id, a.id, r.kind, b.id ORDER BY r.id
        """)
        edges = [tuple(record.values()) for record in records]
    deps = [row for row in edges if row[2] in DEPENDENCY]
    assert deps == base
    graph = adjacency(deps)
    reached = reach(graph, "A")
    weak = reach(adjacency(deps, weak=True), "A")
    if part == 1:
        assert "X" in weak - reached and ("E1", "A", "supplies", "P7") in deps
        print(f"dependency rows={len(deps)} | first hop=A -> P7")
    elif part == 2:
        routes = list(paths(graph, "A", "O1", 3))
        assert routes == [("E1", "E2", "E4"), ("E1", "E3", "E5")]
        assert reached == {"A", "P7", "M1", "M2", "O1"}
        assert weak - reached == {"X"}
        (folder / "exposure-paths.json").write_text(json.dumps(
            {"notice": "N1 v1", "orders": {"O1": routes}}, indent=2))
        print(f"directed={len(reached)} | weak={len(weak)} | paths=2 | orders=O1")
    elif part == 3:
        # region: hub
        mixed = reach(adjacency(edges, weak=True), "A")
        degree = sum("Desk" in (tail, head) for _, tail, _, head in edges)
        orders = {"O1", "O2"}
        assert weak & orders == reached & orders == {"O1"}
        assert mixed & orders == orders and degree == 5
        # endregion
        print(f"Desk degree={degree} | mixed orders=O1,O2 | exposed=O1")
    elif part == 4:
        offers = rows("offers.csv")
        chosen = list(eligible(offers, "M1", "2026-04-02"))
        assert chosen == ["Q1"]
        assert list(eligible(offers, "M1", "2026-04-01")) == ["Q1", "Q2"]
        (folder / "qualification.json").write_text(json.dumps(
            {"module": "M1", "day": "2026-04-02", "offers": chosen}, indent=2))
        print("M1 | 2026-04-02 | Q1 at B | capacity unknown")
    else:
        raise ValueError(part)
