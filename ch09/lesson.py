"""Check shipment assertions against a local shape and signed receipt register.
Book: Chapter 9, section 9.1
Run: python lab.py run 9.1 --run demo
"""
import csv
from itertools import combinations
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF
from rdflib.namespace import PROV, SH

HERE = Path(__file__).parent
KG = Namespace("https://example.org/kg/")


def check(data):
    return validate(data, shacl_graph=str(HERE / "source.ttl"),
                    inference="none")[:2]


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def findings(report):
    # region: locate
    for result in report.subjects(RDF.type, SH.ValidationResult):
        yield (report.value(result, SH.focusNode),
               report.value(result, SH.resultPath),
               report.value(result, SH.sourceConstraintComponent))
    # endregion


def claim_data(rows):
    data = Graph()
    for row in rows:
        subject = KG[row["assertion"]]
        data.add((subject, RDF.type, KG.Assertion))
        data.add((subject, KG.event, KG[row["event"]]))
        data.add((subject, PROV.wasDerivedFrom, KG[row["receipt"]]))
    return data


def disagreements(rows):
    # region: compare
    for left, right in combinations(rows, 2):
        same_slot = all(left[k] == right[k] for k in ("event", "field"))
        start = max(left["start"], right["start"])
        overlap = start < min(left["end"], right["end"])
        if same_slot and overlap and left["value"] != right["value"]:
            yield [left["assertion"], right["assertion"]]
    # endregion


def source_mismatches(rows):
    # region: reconcile
    receipts = {r["receipt"]: r["event"] for r in read_rows("register.csv")}
    return [r for r in rows if receipts.get(r["receipt"]) != r["event"]]
    # endregion


def run(part, folder, driver):
    if part in (1, 2):
        original = Graph().parse(folder / "assertions.ttl", format="turtle")
        data = Graph()
        for triple in original.triples((KG.A31, None, None)):
            data.add(triple)
        assert (KG.A31, RDF.type, KG.Assertion) in data
        assert (KG.A31, PROV.wasDerivedFrom, KG.Dock31) in data
        if part == 1:
            conforms, report = check(data)
            assert conforms and not list(findings(report))
            print("A31 | required source present | conforms=True")
        else:
            data.remove((KG.A31, PROV.wasDerivedFrom, None))
            conforms, report = check(data)
            assert not conforms
            assert list(findings(report)) == [(KG.A31, PROV.wasDerivedFrom, SH.MinCountConstraintComponent)]
            report.serialize(folder / "missing-source-report.ttl", format="turtle")
            print("A31 | prov:wasDerivedFrom | MinCountConstraintComponent")
        return

    rows = read_rows("claims.csv")
    conforms, _ = check(claim_data(rows))
    mismatches = source_mismatches(rows)
    assert conforms and [r["assertion"] for r in mismatches] == ["Review91"]
    if part == 3:
        print("conforms=True | Review91 claims Shipment92 | receipt R91 names Shipment91")
    elif part == 4:
        pairs = list(disagreements(rows))
        assert pairs == [["Review91", "Review92"]]
        packet = {"conforms": bool(conforms), "source_mismatches": mismatches,
                  "conflicting_pairs": pairs, "retained_claims": rows,
                  "decision": "hold for receipt review"}
        (folder / "quality-report.json").write_text(json.dumps(packet, indent=2) + "\n")
        print("retained=2 | conflicting_pairs=1 | hold for receipt review")
    else:
        raise ValueError(part)
