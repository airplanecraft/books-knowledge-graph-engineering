"""Retrieve permitted passages and preserve their supporting routes.
Book: Chapter 15, section 15.1
Run: python lab.py run 15.1 --run demo
"""
import json, math, re
import sqlite3
from pathlib import Path
NOTICE = "Plant A paused production on April 2. Plant B did not pause."
DOCS = [
    ("N1", NOTICE, {"buyer"}, (2, 1)),
    ("N2", "Production schedule for Plant A.", {"buyer"}, (0, 2)),
    ("N3", "Archive index.", {"buyer"}, (0, 0)),
    ("N4", "Production production paused.", {"manager"}, (2, 2)),
]
EDGES = [
    ("A", "P7", "E1"), ("P7", "M1", "E2"), ("M1", "O1", "E3"),
    ("P7", "M2", "E4"), ("M2", "O1", "E5"),
]
FACTS = {"M1": ("R1", "F1"), "M2": ("R2", "F2")}
ALIASES = [("North Works", "east", "A"), ("North Works", "west", "B")]
def cosine(left, right):
    norm = math.hypot(*left) * math.hypot(*right)
    return sum(a*b for a, b in zip(left, right)) / norm if norm else None
def ranks(view):
    query = (1, 1)
    rows = []
    for doc, text, readers, vector in DOCS:
        if view in readers:
            tokens = re.findall(r"[a-z]+", text.lower())
            rows.append((doc, tokens.count("production"), cosine(query, vector)))
    return rows
def link(alias, region=None):
    return sorted(key for name, area, key in ALIASES
                  if name == alias and (region is None or area == region))
def graph(session, limit):
    session.run("""
        UNWIND $edges AS e
        MERGE (a:KG15Node {id:e[0], view:'buyer'})
        MERGE (b:KG15Node {id:e[1], view:'buyer'})
        MERGE (a)-[:KG15_LINK {id:e[2], view:'buyer'}]->(b)
        """, edges=EDGES).consume()
    # region: bounded
    rows = session.run("""
        MATCH p=(:KG15Node {id:$site})-[:KG15_LINK*1..3]->(:KG15Node {id:$order})
        WHERE length(p) <= $limit
          AND all(n IN nodes(p) WHERE n.view=$view)
          AND all(e IN relationships(p) WHERE e.view=$view)
        RETURN [n IN nodes(p) | n.id] AS nodes,
               [e IN relationships(p) | e.id] AS edges
        ORDER BY nodes
        """, site="A", order="O1", view="buyer", limit=limit)
    # endregion
    return [row.data() for row in rows]
def packet(rows, withdrawn=()):
    snippets, paths, orders = [], {}, set()
    for row in rows:
        route, assertion = FACTS[row["nodes"][2]]
        if assertion in withdrawn:
            continue
        key = ("N1", "v1", 0, 37)
        if key not in snippets:
            snippets.append(key)
        paths[route] = dict(id=route, assertion=assertion, snippet=snippets.index(key),
                            **row, order=row["nodes"][-1])
        orders.add(row["nodes"][-1])
    return dict(schema_version=1, view="buyer",
                snippets=[dict(doc=d, version=v, start=s, end=e, text=NOTICE[s:e])
                          for d, v, s, e in snippets],
                paths=list(paths.values()), orders=sorted(orders))
def run(part, folder, driver):
    if part == 1:
        rows = ranks("buyer")
        lexical = sorted(rows, key=lambda r: (-r[1], r[0]))
        semantic = sorted((r for r in rows if r[2] is not None), key=lambda r: -r[2])
        assert [r[0] for r in lexical] == ["N1", "N2", "N3"]
        assert [r[0] for r in semantic] == ["N1", "N2"]
        print("keyword", [(d, k) for d, k, _ in lexical])
        print("cosine", [(d, round(c, 3)) for d, _, c in semantic], "undefined N3")
    elif part == 2:
        candidates = link("North Works")
        assert candidates == ["A", "B"] and link("North Works", "east") == ["A"]
        assert link("North Works", "south") == []
        print("North Works", candidates, "clarify region")
        print("east", link("North Works", "east"), "south", link("North Works", "south"))
    else:
        with driver.session(database="neo4j") as session:
            rows = graph(session, 3)
            assert len(rows) == 2 and graph(session, 2) == []
        if part == 3:
            for row in rows:
                print(" -> ".join(row["nodes"]), row["edges"])
            print("two-hop matches", 0)
            return
        assert part == 4
        with sqlite3.connect(":memory:") as sql:
            sql.execute("CREATE TABLE orders (id TEXT PRIMARY KEY)")
            sql.execute("INSERT INTO orders VALUES ('O1')")
            count = sql.execute("SELECT count(*) FROM orders").fetchone()[0]
        ranked = ranks("buyer")
        hits = [min(ranked, key=lambda r: (-r[1], r[0]))[0],
                min((r for r in ranked if r[2] is not None), key=lambda r: (-r[2], r[0]))[0]]
        assert hits == ["N1","N1"]
        joined = [row for _ in hits for row in rows]
        full = packet(joined)
        before = {tuple(r["edges"]) for r in joined}
        after = {tuple(r["edges"]) for r in full["paths"]}
        assert before == after and len(joined) == 4
        reduced = packet(joined, withdrawn={"F1"})
        assert [r["id"] for r in reduced["paths"]] == ["R2"]
        assert len(full["snippets"]) == len(reduced["snippets"]) == 1
        assert full["orders"] == reduced["orders"] == ["O1"] and count == 1
        print("SQL orders", count, "| document", hits[0], "| graph", len(rows), "routes")
        print("hybrid", len(joined), "rows -> 1 snippet, 2 paths, 1 order")
        print("paths lost before budget", sorted(before-after))
        budget = 1
        print("budget", budget, "kept", [p["id"] for p in full["paths"][:budget]],
              "omitted", [p["id"] for p in full["paths"][budget:]])
        print("withdraw F1 -> 1 snippet, R2, 1 order")
        (folder / "evidence.json").write_text(json.dumps(full, indent=2) + "\n")
