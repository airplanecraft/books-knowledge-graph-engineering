"""Measure a repeatable supplier-to-part lookup.
Book: Chapter 17, section 17.1
Run: python lab.py run 17.1 --run demo
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
from random import Random

# region: workload
def workload():
    rng = Random(17)
    links = [(supplier, part) for supplier in range(32)
             for part in rng.sample(range(1, 65), 8)]
    links.extend([(0, 0), (0, 0), (1, 0)])
    return [dict(s=s, p=p, ticket=t) for t, (s, p) in enumerate(links)]
# endregion

# region: queries
SCAN = """MATCH (s:Ch17Supplier) USING SCAN s:Ch17Supplier
CALL (s) { MATCH (s)-[:CH17_OFFERS]->(p:Ch17Part) RETURN collect(p.id) AS ids }
UNWIND ids AS id WITH s, id WHERE id = $target RETURN s.id AS supplier"""
SEEK = """MATCH (s:Ch17Supplier)-[:CH17_OFFERS]->(p:Ch17Part)
USING INDEX p:Ch17Part(id) WHERE p.id = $target RETURN s.id AS supplier"""
# endregion


def walk(node):
    yield node
    for child in node.get("children", []):
        yield from walk(child)


# region: measure
def measure(session, query, target=0):
    result = session.run("PROFILE " + query, target=target)
    suppliers = [row["supplier"] for row in result]
    nodes = list(walk(result.consume().profile))
    hits = sum(node["dbHits"] for node in nodes)
    return Counter(suppliers), hits, nodes
# endregion


def run(part, folder, driver):
    rows = workload()
    with driver.session(database="neo4j") as session:
        if part == 1:
            seed = """UNWIND $rows AS row
            MERGE (s:Ch17Supplier {id:row.s})
            MERGE (p:Ch17Part {id:row.p})
            MERGE (s)-[:CH17_OFFERS {ticket:row.ticket}]->(p)"""
            session.run(seed, rows=rows).consume()
            count = session.run("MATCH (:Ch17Supplier)-[r:CH17_OFFERS]->(:Ch17Part) RETURN count(r) AS n").single()["n"]
            assert count == len(rows)
            (folder / "ch17-workload.json").write_text(json.dumps(rows))
            print(f"Seed 17 | suppliers 32 | offers {count}")
        elif part == 2:
            result = session.run("EXPLAIN " + SCAN, target=0)
            assert list(result) == []
            assert result.consume().plan
            bag, hits, nodes = measure(session, SCAN)
            assert bag == Counter({0: 2, 1: 1})
            print("EXPLAIN returned a plan and zero data rows")
            for node in reversed(nodes):
                name = node["operatorType"].split("@")[0]
                print(f"{name} | rows {node['rows']} | hits {node['dbHits']}")
        elif part == 3:
            session.run("CREATE INDEX ch17_part_id IF NOT EXISTS FOR (p:Ch17Part) ON (p.id)").consume()
            session.run("CALL db.awaitIndex('ch17_part_id', 60)").consume()
            baseline, before, _ = measure(session, SCAN)
            candidate, after, nodes = measure(session, SEEK)
            assert baseline == candidate and after < before
            assert any("IndexSeek" in n["operatorType"] for n in nodes)
            print(f"Supplier scan {before} hits | part seek {after} hits")
        elif part == 4:
            # region: equivalence
            expected = Counter(row["s"] for row in rows if row["p"] == 0)
            baseline, _, _ = measure(session, SCAN)
            candidate, _, _ = measure(session, SEEK)
            assert expected == baseline == candidate
            lossy = SEEK.replace("RETURN s.id", "RETURN DISTINCT s.id")
            distinct, _, _ = measure(session, lossy)
            assert distinct != expected
            encoded = json.dumps(sorted(candidate.items())).encode()
            checksum = hashlib.sha256(encoded).hexdigest()
            # endregion
            (folder / "ch17-result.sha256").write_text(checksum + "\n")
            print(f"Supplier multiplicities {sorted(candidate.items())}")
            print(f"DISTINCT rejected | result SHA-256 {checksum}")
        else:
            raise ValueError("Expected section 1 through 4")
