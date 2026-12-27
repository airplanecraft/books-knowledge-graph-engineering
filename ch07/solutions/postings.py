"""Check the postings example.
Book: Chapter 7, section 7.1
Run: python ch07/solutions/postings.py
"""
from datetime import date
from rdflib import Graph, Literal, Namespace, RDF

KG = Namespace("https://example.org/kg/")
facts = Graph()
for key, start, end in [
    ("Posting1", date(2024, 1, 1), date(2024, 6, 30)),
    ("Posting2", date(2025, 2, 1), date(2025, 4, 30)),
]:
    subject = KG[key]
    for predicate, value in [(RDF.type, KG.Posting), (KG.office, KG.North),
                             (KG.person, KG.Jo), (KG.start, Literal(start)),
                             (KG.end, Literal(end))]:
        facts.add((subject, predicate, value))
    assert facts.value(subject, KG.end) == Literal(end)
assert len(list(facts.subjects(KG.person, KG.Jo))) == 2
print(facts.serialize(format="turtle"))
