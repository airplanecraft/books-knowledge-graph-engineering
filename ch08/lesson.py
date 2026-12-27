"""Check the lesson example.
Book: Chapter 8, section 8.1
Run: python lab.py run 8.1 --run demo
"""
import csv
from datetime import date
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import PROV, RDF, XSD

KG = Namespace("https://example.org/kg/")
HERE = Path(__file__).resolve().parent


def load(folder):
    graph = Graph().parse(folder / "events.ttl", format="turtle")
    graph.bind("kg", KG)
    graph.bind("prov", PROV)
    with (HERE / "dock.csv").open(newline="", encoding="utf-8") as stream:
        for line, row in enumerate(csv.DictReader(stream), start=2):
            event = KG[row["event"]]
            assert (event, RDF.type, KG.Shipment) in graph
            assert (event, KG.part, KG[row["part"]]) in graph
            assert (event, KG.day, Literal(row["day"], datatype=XSD.date)) in graph
            claim, source = KG[row["assertion"]], KG[row["source"]]
            activity = KG[row["activity"]]
            # region: evidence
            graph.add((claim, RDF.type, KG.Assertion))
            graph.add((claim, KG.event, event))
            graph.add((claim, KG.dockName, Literal(row["name"])))
            graph.add((claim, PROV.wasDerivedFrom, source))
            graph.add((source, KG.file, Literal("ch08/dock.csv")))
            graph.add((source, KG.line, Literal(line)))
            # endregion
            # region: activity
            graph.add((claim, PROV.wasGeneratedBy, activity))
            graph.add((activity, RDF.type, PROV.Activity))
            graph.add((activity, PROV.used, source))
            graph.add((activity, PROV.wasAssociatedWith, KG.DockDesk))
            graph.add((KG.DockDesk, RDF.type, PROV.Agent))
            # endregion
            for field, prop in [("valid_from", KG.validFrom), ("valid_to", KG.validTo),
                                ("recorded", KG.recorded)]:
                graph.add((claim, prop, Literal(row[field], datatype=XSD.date)))
    return graph


def select(graph, event, business, cutoff):
    """Return the latest visible applicable claim for this event's dock name."""
    # region: select
    candidates = []
    for claim in graph.subjects(KG.event, event):
        start = graph.value(claim, KG.validFrom).toPython()
        end = graph.value(claim, KG.validTo).toPython()
        recorded = graph.value(claim, KG.recorded).toPython()
        if start <= business < end and recorded <= cutoff:
            candidates.append((recorded, claim))
    if not candidates:
        return None
    latest = max(stamp for stamp, _ in candidates)
    winners = [claim for stamp, claim in candidates if stamp == latest]
    if len(winners) != 1:
        raise ValueError("Conflicting dock names at the latest record date")
    return winners[0]
    # endregion


def run(part, folder, driver):
    graph = load(folder)
    if part == 1:
        source = graph.value(KG.A31, PROV.wasDerivedFrom)
        assert source == KG.Dock31 and graph.value(source, KG.line).toPython() == 2
        print(f"A31 -> Dock31 -> {graph.value(source, KG.file)} line {graph.value(source, KG.line)}")
    elif part == 2:
        activity = graph.value(KG.A31C, PROV.wasGeneratedBy)
        assert (activity, PROV.used, KG.Dock31C) in graph
        assert (activity, PROV.wasAssociatedWith, KG.DockDesk) in graph
        print("A31C <- Import3 used Dock31C, associated with DockDesk")
    elif part == 3:
        for cutoff, expected in [(2, None), (9, KG.A31), (10, KG.A31C)]:
            claim = select(graph, KG.Shipment31, date(2026, 4, 2), date(2026, 4, cutoff))
            assert claim == expected
            name = graph.value(claim, KG.dockName) if claim else "unknown"
            print(f"April 2 as known April {cutoff}: {name}")
    elif part == 4:
        target = folder / "assertions.ttl"
        graph.serialize(destination=target, format="turtle")
        saved = Graph().parse(target, format="turtle")
        # region: replay
        business = date(2026, 4, 2)
        for cutoff in [date(2026, 4, 9), date(2026, 4, 10)]:
            claim = select(saved, KG.Shipment31, business, cutoff)
            source = saved.value(claim, PROV.wasDerivedFrom)
            line = saved.value(source, KG.line)
            name = saved.value(claim, KG.dockName)
            print(f"{cutoff} | {name} | dock.csv line {line}")
        # endregion
        assert select(saved, KG.Shipment31, business, date(2026, 4, 9)) == KG.A31
        assert select(saved, KG.Shipment31, business, date(2026, 4, 10)) == KG.A31C
    else:
        raise ValueError("Expected part 1 through 4")
