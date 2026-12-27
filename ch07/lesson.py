"""Check the lesson example.
Book: Chapter 7, section 7.1
Run: python lab.py run 7.1 --run demo
"""
from datetime import date
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, RDFS, XSD

KG = Namespace("https://example.org/kg/")
HERE = Path(__file__).parent

def graph():
    result = Graph()
    result.bind("kg", KG)
    return result

def supply(folder):
    # region: supply
    facts = graph()
    statement = (KG.Plant2, KG.supplies, KG.P7)
    facts.add(statement)
    facts.add(statement)
    path = folder / "supply.ttl"
    facts.serialize(destination=path, format="turtle")
    restored = Graph().parse(path, format="turtle")
    assert statement in restored and len(restored) == 1
    # endregion
    print("Plant2 supplies P7 | distinct statements=1")

def names():
    # region: names
    facts = graph()
    for site in (KG.Plant2, KG.Plant9):
        facts.add((site, RDFS.label, Literal("North")))
    sites = sorted(facts.subjects(RDFS.label, Literal("North")))
    # endregion
    assert sites == [KG.Plant2, KG.Plant9]
    print("North |", ", ".join(facts.qname(site) for site in sites))

def search(facts, cutoff):
    # region: query
    query = """
        PREFIX kg: <https://example.org/kg/>
        SELECT ?shipment ?day WHERE {
          ?shipment a kg:Shipment .
          ?shipment kg:part kg:P7 .
          ?shipment kg:day ?day .
          FILTER (?day >= ?cutoff)
        }
        ORDER BY ?day ?shipment
    """
    return list(facts.query(query, initBindings={"cutoff": Literal(cutoff)}))
    # endregion

def dates():
    facts = Graph().parse(HERE / "events.ttl")
    for cutoff, expected in [(date(2026, 4, 3), [KG.Shipment32]),
                             (date(2026, 4, 2), [KG.Shipment31, KG.Shipment32])]:
        rows = search(facts, cutoff)
        assert [r.shipment for r in rows] == expected
        print(cutoff, "|", ", ".join(facts.qname(r.shipment) for r in rows))

def encode(rows):
    facts = graph()
    # region: encode
    for key, part, day in rows:
        subject = KG[key]
        facts.add((subject, RDF.type, KG.Shipment))
        facts.add((subject, KG.part, KG[part]))
        facts.add((subject, KG.day, Literal(day, datatype=XSD.date)))
    # endregion
    return facts

def decode(facts):
    rows = {}
    for subject in facts.subjects(RDF.type, KG.Shipment):
        part = facts.value(subject, KG.part, any=False)
        day = facts.value(subject, KG.day, any=False)
        assert part is not None and day is not None and day.datatype == XSD.date
        assert isinstance(day.toPython(), date) and str(part).startswith(str(KG))
        rows[str(subject).removeprefix(str(KG))] = (
            str(part).removeprefix(str(KG)), str(day))
    return rows

def round_trip(folder, driver):
    seed = [("Shipment31", "P7", "2026-04-02"), ("Shipment32", "P7", "2026-04-05")]
    with driver.session(database="neo4j") as session:
        session.run("""
            UNWIND $rows AS r
            MERGE (s:Ch07Shipment {id:r[0]})
            SET s.part = r[1], s.day = date(r[2])
        """, rows=seed).consume()
        rows = session.run("""
            MATCH (s:Ch07Shipment) WHERE s.id IN $keys
            RETURN s.id, s.part, toString(s.day) ORDER BY s.id
        """, keys=[r[0] for r in seed]).values()
    # region: compare
    expected = {key: (part, day) for key, part, day in rows}
    assert len(expected) == len(rows) == 2
    path = folder / "events.ttl"
    encode(rows).serialize(destination=path, format="turtle")
    restored = Graph().parse(path, format="turtle")
    assert decode(restored) == expected
    # endregion
    assert set(restored) == set(Graph().parse(HERE / "events.ttl"))
    for key, (part, day) in sorted(decode(restored).items()):
        print(key, part, day)
    print("events.ttl | keyed rows match")

def run(part, folder, driver):
    if part == 1:
        supply(folder)
    elif part == 2:
        names()
    elif part == 3:
        dates()
    elif part == 4:
        round_trip(folder, driver)
    else:
        raise ValueError(part)
