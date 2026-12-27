"""Import a buyer, a purchase and an immutable delivery request.
Book: Chapter 5, section 5.1
Run: python lab.py run 5.1 --run demo
"""
import json
from neo4j.exceptions import ConstraintError


# region: lookup
def lookup(session, key):
    result = session.run(
        "MATCH (b:ImportBuyer {id:$key}) RETURN b.id AS id",
        key=key,
    )
    return [row["id"] for row in result]
# endregion


# region: constraints
def protect(session):
    for label in ("ImportBuyer", "ImportPurchase", "ImportRequest"):
        session.run(
            f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) "
            "REQUIRE n.id IS UNIQUE"
        ).consume()
# endregion


# region: order
def put_order(tx, buyer, name, purchase):
    tx.run("MERGE (b:ImportBuyer {id:$buyer}) SET b.name=$name",
           buyer=buyer, name=name).consume()
    tx.run("MERGE (:ImportPurchase {id:$purchase})",
           purchase=purchase).consume()
    tx.run("""
        MATCH (b:ImportBuyer {id:$buyer}), (p:ImportPurchase {id:$purchase})
        MERGE (b)-[:IMPORT_PLACED]->(p)
        """, buyer=buyer, purchase=purchase).consume()
# endregion


class Interrupted(Exception):
    pass


# region: request
def deliver(tx, key, buyer, name, purchase, interrupt=False):
    record = tx.run("""
        MERGE (r:ImportRequest {id:$key})
        ON CREATE SET r.payload=$payload
        RETURN r.payload=$payload AS same
        """, key=key, payload=json.dumps([buyer, name, purchase])
    ).single(strict=True)
    if not record["same"]:
        return "conflict"
    if interrupt:
        raise Interrupted()
    put_order(tx, buyer, name, purchase)
    return "applied"
# endregion


def count_order(session, buyer, purchase):
    return session.run("""
        MATCH (:ImportBuyer {id:$buyer})-[r:IMPORT_PLACED]->
              (:ImportPurchase {id:$purchase})
        RETURN count(r) AS edges
        """, buyer=buyer, purchase=purchase).single(strict=True)["edges"]


def run(part, folder, driver):
    with driver.session(database="neo4j") as session:
        if part == 1:
            assert json.loads((folder / "vocabulary.json").read_text())["version"] == 1
            driver.verify_connectivity()
            session.run("MERGE (:ImportBuyer {id:'B5'})").consume()
            found = lookup(session, "B5")
            absent = lookup(session, "B'5")
            assert found == ["B5"] and absent == []
            print(f"buyer={found[0]} quoted-key rows={len(absent)}")
        elif part == 2:
            protect(session)
            try:
                session.run("CREATE (:ImportBuyer {id:'B5'})").consume()
            except ConstraintError:
                assert lookup(session, "B5") == ["B5"]
                print("duplicate rejected | B5 rows=1")
            else:
                raise AssertionError("Expected a uniqueness violation")
        elif part == 3:
            for name in ("Cedar Supply", "Cedar Works", "Cedar Works"):
                session.execute_write(put_order, "B5", name, "P5")
            names = session.run("MATCH (b:ImportBuyer {id:'B5'}) RETURN b.name").value()
            edges = count_order(session, "B5", "P5")
            assert names == ["Cedar Works"] and edges == 1
            print(f"buyer={names[0]} purchase=P5 edges={edges}")
        elif part == 4:
            request = ("R5", "B5", "Cedar Works", "P6")
            try:
                session.execute_write(deliver, *request, interrupt=True)
            except Interrupted:
                remaining = session.run(
                    "MATCH (r:ImportRequest {id:'R5'}) RETURN count(r)"
                ).single(strict=True)[0]
                assert remaining == count_order(session, "B5", "P6") == 0
                print("after interruption | requests=0 edges=0")
            else:
                raise AssertionError("Expected the interruption")
            for _ in range(2):
                outcome = session.execute_write(deliver, *request)
                assert outcome == "applied"
            outcome = session.execute_write(deliver, *request[:3], "P7")
            bad = session.run("MATCH (p:ImportPurchase {id:'P7'}) RETURN count(p)").single()[0]
            edges = count_order(session, "B5", "P6")
            assert outcome == "conflict" and edges == 1 and bad == 0
            print(f"after replay | P6 edges={edges} | P7={outcome} nodes={bad}")
        else:
            raise ValueError(part)
