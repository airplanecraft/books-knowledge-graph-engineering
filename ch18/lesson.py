"""Rehearse a versioned release and correction replay.
Book: Chapter 18, section 18.1
Run: python lab.py run 18.1 --run demo
"""
import hashlib
import json
from pathlib import Path
BASE = Path(__file__).parent
FILES = {"rules.json": {"version": 3, "relation": "CH18_SUPPORTS"},
         "input.json": {"order": "O8", "source": "A"},
         "grants-at-freeze.json": {"generation": 1, "buyer": ["A"]},
         "recording.json": {"answer": "O8", "citation": "A", "rule": 2},
         "pending.json": [[2, "B"], [3, "C"]]}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# region: manifest
def freeze(release):
    release.mkdir(exist_ok=True)
    for name, data in FILES.items():
        (release/name).write_text(json.dumps(data, sort_keys=True) + "\n")
    manifest = {name: digest(release/name) for name in FILES}
    (release/"manifest.json").write_text(json.dumps(manifest, indent=2))

def verify(release):
    manifest = json.loads((release/"manifest.json").read_text())
    assert set(manifest) == set(FILES)
    assert all(digest(release/name) == value for name, value in manifest.items())
# endregion

# region: health
ORPHANS = """MATCH (s:Ch18Source)
WHERE NOT (s)-[:CH18_SUPPORTS]->(:Ch18Order)
RETURN s.id AS id ORDER BY id"""
# endregion

def history(tx):
    return tx.run("""MATCH (s:Ch18Source)-[e:CH18_SUPPORTS]->(:Ch18Order {id:'O8'})
                     RETURN e.seq,s.id ORDER BY e.seq""").values()

# region: apply
def apply(tx, seq, source, simulate=False):
    rows = history(tx)
    existing = dict(rows)
    if seq in existing:
        return "duplicate" if existing[seq] == source else "conflict"
    if seq != max(existing) + 1:
        return "gap"
    tx.run("""MATCH (o:Ch18Order {id:'O8'})
              MERGE (s:Ch18Source {id:$source})
              CREATE (s)-[:CH18_SUPPORTS {seq:$seq}]->(o)""",
           seq=seq, source=source).consume()
    if simulate:
        raise InterruptedError("interrupt before commit")
    return "applied"
# endregion

# region: view
def view(rows, cutoff, grants, role):
    eligible = [row for row in rows if row[0] <= cutoff]
    if eligible:
        source = eligible[-1][1]
        if source in grants.get(role, []):
            return [("O8", source)]
    return []
# endregion

def run(part, folder, driver):
    release = folder/"release"
    with driver.session(database="neo4j") as session:
        if part == 1:
            freeze(release)
            session.run("MATCH (n) WHERE n:Ch18Order OR n:Ch18Source DETACH DELETE n").consume()
            session.run("""CREATE (:Ch18Source {id:'A'})-[:CH18_SUPPORTS {seq:1}]->
                                  (:Ch18Order {id:'O8'})""").consume()
            verify(release)
            assert history(session) == [[1, "A"]]
            print("Frozen files=5 rule=3 watermark=1")
        elif part == 2:
            verify(release)
            session.run("MERGE (:Ch18Source {id:'unlinked'})").consume()
            orphans = session.run(ORPHANS).value()
            recording = json.loads((release/"recording.json").read_text())
            rule = json.loads((release/"rules.json").read_text())
            assert orphans == ["unlinked"] and recording["rule"] != rule["version"]
            print("Orphan=unlinked cachedRule=2 releaseRule=3")
        elif part == 3:
            state = folder/"manifest.json"
            if state.exists():
                assert json.loads(state.read_text()).get("restored_from"), "Use the restored run."
            verify(release)
            assert history(session) == [[1, "A"]]
            assert session.run(ORPHANS).value() == ["unlinked"]
            print("Recovered O8 <- A at 1; orphan retained; five file digests match")
        elif part == 4:
            verify(release)
            events = json.loads((release/"pending.json").read_text())
            if len(history(session)) == 1:
                assert session.execute_write(apply, *events[1]) == "gap"
                try:
                    session.execute_write(apply, *events[0], simulate=True)
                except InterruptedError:
                    pass
                assert history(session) == [[1, "A"]]
            for seq, source in events:
                assert session.execute_write(apply, seq, source) in {"duplicate", "applied"}
            assert session.execute_write(apply, 2, "X") == "conflict"
            assert [session.execute_write(apply, *event) for event in events] == ["duplicate"] * 2
            rows = history(session)
            assert rows == [[1, "A"], [2, "B"], [3, "C"]]
            path = BASE/"current-grants.json"
            grants = json.loads(path.read_text()) if path.exists() else {}
            assert grants.get("generation") == 2, "Current grants unavailable. Refuse query."
            assert view(rows, 1, grants, "buyer") == [] and view(rows, 2, grants, "buyer") == [("O8","B")]
            assert view(rows, 1, grants, "auditor") == [("O8","A")]
            assert view(rows, 3, grants, "buyer") == [] and view(rows, 3, grants, "auditor") == []
            print("History=1:A,2:B,3:C duplicates=2 conflict=held")
            print("Buyer at 1=hidden at 2=O8/B at 3=hidden; auditor at 1=O8/A")
