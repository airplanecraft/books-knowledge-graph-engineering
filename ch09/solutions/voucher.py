"""Check the voucher example.
Book: Chapter 9, section 9.1
Run: python ch09/solutions/voucher.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import KG, PROV, RDF, SH, Graph, check, findings

data = Graph()
data.add((KG.V93, RDF.type, KG.Assertion))
data.add((KG.V93, KG.event, KG.Shipment93))
conforms, report = check(data)
assert not conforms
assert list(findings(report)) == [(KG.V93, PROV.wasDerivedFrom, SH.MinCountConstraintComponent)]
print("V93 needs prov:wasDerivedFrom")
data.add((KG.V93, PROV.wasDerivedFrom, KG.Voucher93))
assert check(data)[0]
print("V93 cites Voucher93")
