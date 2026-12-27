"""Check the missing example.
Book: Chapter 7, section 7.1
Run: python ch07/solutions/missing.py
"""
from datetime import date
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF

KG = Namespace("https://example.org/kg/")
facts = Graph().parse(Path(__file__).resolve().parents[1] / "events.ttl")
facts.remove((KG.Shipment31, KG.day, None))
known = set(facts.subjects(RDF.type, KG.Shipment))
undated = {s for s in known if not list(facts.objects(s, KG.day))}
earlier = {s for s in known for day in facts.objects(s, KG.day)
           if day.toPython() < date(2026, 4, 5)}
assert undated == {KG.Shipment31} and earlier == set()
print("missing day:", sorted(facts.qname(s) for s in undated))
print("known earlier:", sorted(facts.qname(s) for s in earlier))
