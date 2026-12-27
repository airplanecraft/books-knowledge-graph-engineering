"""Read the procurement desk's worksheets.
Book: Chapter 4, section 4.1
Run: python lab.py run 4.1 --run demo
"""
import csv
import json
from pathlib import Path

SOURCE = Path(__file__).parent


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


# region: admission
def accepts(fact, rule, parents):
    def belongs(actual, required):
        while actual != required and actual in parents:
            actual = parents[actual]
        return actual == required

    return (fact["relation"] == rule["relation"]
            and belongs(fact["declared_class"], rule["domain"])
            and belongs(fact["object_class"], rule["range"]))
# endregion


def run(part, folder, driver):
    name = f"4.{part}.csv"
    submitted = folder / "manual" / name
    if not submitted.is_file():
        raise ValueError(f"Save your table in manual/{name}.")
    fields, rows = read(submitted)
    wanted_fields, expected = read(SOURCE / name)
    if fields != wanted_fields or sorted(map(dict_key, rows)) != sorted(map(dict_key, expected)):
        raise ValueError(f"Check the headings and facts in manual/{name}.")
    if part == 1:
        for row in sorted(rows, key=lambda row: row["relation"]):
            print(row["question"], row["subject"], row["relation"], row["object"])
    elif part == 2:
        for row in sorted(rows, key=lambda row: row["link"]):
            print(row["link"], row["left"], "->", row["right"])
    elif part == 3:
        links = read(folder / "manual" / "4.2.csv")[1]
        parents = {r["left"]: r["right"] for r in links if r["link"] == "subclass"}
        factory = next(r for r in rows if r["subject"] == "F2")
        assert parents[factory["declared_class"]] == "Factory"
        print(factory["subject"], "is a Factory through", factory["declared_class"])
        print("BUILDS implies Factory at the start and Module at the end.")
    elif part == 4:
        facts = read(folder / "manual" / "4.3.csv")[1]
        links = read(folder / "manual" / "4.2.csv")[1]
        parents = {r["left"]: r["right"] for r in links if r["link"] == "subclass"}
        rules = {r["relation"]: r for r in rows}
        for fact in facts:
            assert accepts(fact, rules[fact["relation"]], parents)
        # region: counterexample
        signer = next(f for f in facts if f["subject"] == "L2")
        candidate = dict(signer, relation="BUILDS")
        assert not accepts(candidate, rules["BUILDS"], parents)
        # endregion
        vocabulary = {"version": 1, "relations": rules, "links": links}
        target = folder / "vocabulary.json"
        target.write_text(json.dumps(vocabulary, indent=2) + "\n", encoding="utf-8")
        assert json.loads(target.read_text()) == vocabulary
        print("L2 SIGNS_FOR M7 admitted")
        print("L2 BUILDS M7 held for review")
        print("Saved vocabulary.json version", vocabulary["version"])


def dict_key(row):
    return tuple(row.items())
