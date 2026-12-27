"""Check an independent fictional claim investigation against its source rows.
Book: Chapter 20, section 20.1
Run: python lab.py run 20.1 --run claims
"""
import csv
import json
from pathlib import Path
import sqlite3

DATA = Path(__file__).parent / "data"


def records():
    with (DATA / "records.csv").open() as stream:
        return list(csv.DictReader(stream))


def require(test, message):
    if not test:
        raise ValueError(message)


def run(part, folder, driver):
    submission = folder / "submission"
    rows = records()
    if part == 1:
        keys = json.loads((submission / "keys.json").read_text())
        expected = {
            "case": {"C7"}, "applicant": {"A1", "A2"}, "account": {"J9"},
            "identity": {"H1", "H2"}, "payout": {"T1", "T2"},
        }
        require(keys.keys() == expected.keys() and all(
            sorted(keys[k]) == sorted(v) for k, v in expected.items()
        ), "Recheck the distinct keys for each unit.")
        print("case=1 applicants=2 accounts=1 identities=2 payouts=2")
        return
    with driver.session(database="neo4j") as session:
        if part == 2:
            edges = json.loads((submission / "edges.json").read_text())
            expected = [[r["source"], r["subject"], r["object"]] for r in rows
                        if r["kind"] in ("claimant", "account-use", "identity")]
            require(sorted(edges) == sorted(expected), "Check endpoints and source IDs.")
            session.run("""
                UNWIND $edges AS row
                MERGE (a:Claim20 {id:row[1]})
                MERGE (b:Claim20 {id:row[2]})
                MERGE (a)-[:CLAIM20_LINK {source:row[0]}]->(b)
            """, edges=edges).consume()
            result = session.run("""
                MATCH (account:Claim20 {id:'J9'})<-[use:CLAIM20_LINK]-(a)
                MATCH (a)-[id:CLAIM20_LINK]->(h)
                WHERE id.source IN ['I1','I2']
                RETURN a.id AS applicant,h.id AS identity ORDER BY applicant
            """).values()
            require(result == [["A1","H1"],["A2","H2"]], "Review the identity joins.")
            print("J9 applicants=A1,A2 identity_sources=I1,I2 identities=H1,H2")
        elif part == 3:
            answer = json.loads((submission / "reconcile.json").read_text())
            payments = [r for r in rows if r["kind"] == "payout"]
            support = [r for r in rows if r["kind"] == "supports"]
            session.run("""
                UNWIND $rows AS r
                MERGE (p:Payout20 {id:r.source})
                SET p.cents=toInteger(r.cents),p.claim=r.subject,p.applicant=r.object
            """, rows=payments).consume()
            session.run("""
                UNWIND $rows AS r MATCH (p:Payout20 {id:r.object})
                MERGE (s:Support20 {id:r.source}) MERGE (s)-[:DOCUMENTS20]->(p)
            """, rows=support).consume()
            with (DATA / "notices.csv").open() as stream:
                notices = list(csv.DictReader(stream))
            owners, withdrawn_support, withdrawn_payments = {}, [], []
            with sqlite3.connect(":memory:") as ledger:
                ledger.execute("CREATE TABLE pay(id TEXT PRIMARY KEY, claim TEXT, cents INTEGER)")
                ledger.executemany("INSERT INTO pay VALUES(?,?,?)",
                                   [(r["source"],r["subject"],int(r["cents"])) for r in payments])
                for version in ("v1","v2","v3"):
                    for n in notices:
                        if n["version"] != version:
                            continue
                        if n["action"] in ("approved","correct"):
                            owners[n["subject"]] = n["object"]
                        elif n["action"] == "withdraw-support":
                            withdrawn_support.append(n["subject"])
                        else:
                            withdrawn_payments.append(n["subject"])
                    paths = session.run("""
                        MATCH (s:Support20)-[:DOCUMENTS20]->(p:Payout20 {claim:'C7'})
                        WHERE NOT s.id IN $supports AND NOT p.id IN $payments
                        RETURN p.id,p.cents,p.applicant ORDER BY p.id,s.id
                    """, supports=withdrawn_support, payments=withdrawn_payments).values()
                    unique = {p:(c,a) for p,c,a in paths}
                    totals = {}
                    for cents, applicant in unique.values():
                        person = owners[applicant]
                        totals[person] = totals.get(person,0) + cents
                    amount = sum(totals.values())
                    independent = {p:c for p,c in ledger.execute(
                        "SELECT id,cents FROM pay WHERE claim='C7'") if p not in withdrawn_payments}
                    require(set(independent) == set(unique), "Ledger and graph payment IDs disagree.")
                    require(sum(independent.values()) == amount, "Ledger and graph amounts disagree.")
                    result = dict(paths=sum(c for _,c,_ in paths),
                                  amounts=sum({c for _,c,_ in paths}), case=amount,
                                  owners=totals, payments=sorted(unique))
                    require(answer.get(version) == result, f"Review {version} against the ledger.")
                    print(f"{version} paths={result['paths']} amounts={result['amounts']} case={amount} owners={totals}")
        elif part == 4:
            ticket = json.loads((submission / "review.json").read_text())
            expected = dict(case="C7",version="v3",role="desk",payments=["T1"],
                            cents=100,citations=["F1","E1","T1"],status="review",
                            question="verify-authority")
            require(ticket == expected, "Check the desk projection, citations and decision boundary.")
            print("desk case=C7 version=v3 visible_payouts=T1 cents=100 decision=review")
