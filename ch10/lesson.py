"""Audit facility matches and replay their correction.
Book: Chapter 10, section 10.1
Run: python lab.py run 10.1 --run demo
"""
import csv
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent
TRUTH = {"AB", "AD", "BD"}


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def equal(left, right, field):
    return bool(left[field]) and left[field] == right[field]


# region: score
def score(left, right):
    weights = {"registry": 5, "name": 2, "address": 2, "phone": 2}
    return sum(weight for field, weight in weights.items()
               if equal(left, right, field))


def decide(points, cutoff=4):
    if points >= cutoff:
        return "accept"
    return "review" if points >= 2 else "reject"
# endregion


def run(part, folder, driver):
    records = rows("records.csv")
    pairs = {a["key"] + b["key"]: (a, b) for a, b in combinations(records, 2)}
    blocked = {k for k, (a, b) in pairs.items() if equal(a, b, "address")}
    candidates = blocked | {k for k, (a, b) in pairs.items() if equal(a, b, "registry")}
    if part == 1:
        print("Address candidates:", *sorted(blocked))
        print("Missed known pairs:", *sorted(TRUTH - blocked))
        print("After registry pass:", *sorted(candidates))
        assert TRUTH - candidates == {"BD"}
    elif part == 2:
        for key in sorted(candidates):
            points = score(*pairs[key])
            print(key, points, decide(points))
        assert decide(score(*pairs["AC"])) == "review"
    elif part == 3:
        accepted = {k for k in candidates if decide(score(*pairs[k])) == "accept"}
        tp, fp, fn = len(accepted & TRUTH), len(accepted - TRUTH), len(TRUTH - accepted)
        print(f"TP={tp} FP={fp} FN={fn} precision={tp/(tp+fp):.3f} recall={tp/(tp+fn):.3f}")
        group = {"A"}
        while True:
            expanded = group.union(*(set(k) for k in accepted if group.intersection(k)))
            if expanded == group:
                break
            group = expanded
        implied = {"".join(p) for p in combinations(sorted(group), 2)}
        print("Group:", *sorted(group), "false implied pairs:", *sorted(implied - TRUTH))
        assert implied - TRUTH == {"AC", "BC", "CD"}
    elif part == 4:
        mapping = rows("mapping.csv")
        query = (HERE / "view.cypher").read_text()
        with driver.session(database="neo4j") as session:
            def replay(tx):
                tx.run("""
                    UNWIND $mapping AS item
                    MERGE (r:K10Record {key:item.key})
                    MERGE (m:K10Map {version:item.version, key:item.key})
                    SET m.canonical=item.canonical, m.evidence=item.evidence,
                        m.decision=item.decision
                    MERGE (m)-[:IDENTIFIES]->(r)
                """, mapping=mapping).consume()
                tx.run("""
                    UNWIND $reports AS report
                    MATCH (r:K10Record {key:report.key})
                    MERGE (f:K10Fact {id:report.fact})
                    MERGE (r)-[:REPORTS]->(f)
                """, reports=rows("reports.csv")).consume()
                return {v: tx.run(query, version=v).data() for v in ("v1", "v2")}
            views = session.execute_write(replay)
        for version, data in views.items():
            for row in data:
                print(version, row["factory"], row["fact"], "+".join(row["sources"]))
        assert views["v1"] == [dict(factory="F1", fact="M8", sources=["A", "C"])]
        assert views["v2"] == [dict(factory=factory, fact="M8", sources=[key])
                               for factory, key in [("F1", "A"), ("F2", "C")]]
        (folder / "mapping-v2.json").write_text(json.dumps(
            {r["key"]: r["canonical"] for r in mapping if r["version"] == "v2"}
        ) + "\n")
    else:
        raise ValueError(part)
