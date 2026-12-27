"""Audit answers against a versioned purchase evidence packet.
Book: Chapter 16, section 16.1
Run: python lab.py run 16.1 --run demo
"""
from pathlib import Path
import json

HERE = Path(__file__).parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


# region: context
def context(packet, role, version, withdrawn=()):
    if role != packet["view"]:
        return []
    rows = []
    for path in packet["paths"]:
        source = packet["snippets"][path["snippet"]]
        if source["version"] != version or path["assertion"] in withdrawn:
            continue
        rows.append((path, source))
    return rows
# endregion


# region: template
def answer(rows):
    if not rows:
        return "Insufficient evidence in this view."
    return "\n".join(
        f'Check {p["order"]} via {" > ".join(p["nodes"][:-1])} [{p["id"]}].'
        for p, _ in rows
    )
# endregion


# region: metrics
def counts(gold, observed):
    entity, routes, refuse = gold
    link, found, supported, issued, refused = observed
    return [(int(entity is not None and entity == link), int(entity is not None)),
            (len(routes & found), len(routes)), (supported, issued),
            (int(refuse and refused), int(refuse))]


def ratio(pair):
    hit, total = pair
    return f"{hit}/{total}" if total else "undefined"
# endregion


def run(part, folder, driver):
    packet = read(folder / "evidence.json")
    assert packet["schema_version"] == 1
    rows = context(packet, "buyer", "v1")
    if part == 1:
        for p, s in rows:
            print(f'[{p["id"]}] {s["doc"]}@{s["version"]} '
                  f'{s["start"]}..{s["end"]} {p["assertion"]} '
                  f'{" > ".join(p["edges"])}')
        assert [p["id"] for p, _ in rows] == ["R1", "R2"]
        assert len({p["order"] for p, _ in rows}) == 1
    elif part == 2:
        print(answer(rows))
        replay = read(HERE / "replay.json")
        print("Replay:", replay["response"])
        assert "[R1]" in replay["response"] and "before placing" in replay["response"]
        print("Supplied audit: placement timing unsupported.")
    elif part == 3:
        cases = [
            (("A", {"R1", "R2"}, False), ("A", {"R1"}, 1, 2, False)),
            ((None, set(), True), (None, set(), 0, 0, True)),
        ]
        scores = [counts(gold, observed) for gold, observed in cases]
        totals = [tuple(map(sum, zip(*column))) for column in zip(*scores)]
        for name, score in zip(("lookup", "restricted", "pooled"), [*scores, totals]):
            print(name, *(ratio(p) for p in score))
        assert totals == [(1, 1), (1, 2), (1, 2), (1, 1)]
    elif part == 4:
        for label, role, version, withdrawn in [
            ("buyer", "buyer", "v1", ()), ("corrected", "buyer", "v1", ("F1",)),
            ("restricted", "guest", "v1", ()), ("missing", "buyer", "v2", ())
        ]:
            selected = context(packet, role, version, withdrawn)
            ids = [p["id"] for p, _ in selected]
            orders = sorted({p["order"] for p, _ in selected})
            reply = answer(selected)
            assert ids == {"buyer": ["R1", "R2"], "corrected": ["R2"],
                           "restricted": [], "missing": []}[label]
            assert all(f"[{key}]" in reply for key in ids)
            assert bool(orders) == (reply != "Insufficient evidence in this view.")
            print(label, ",".join(ids) or "-", ",".join(orders) or "-", reply.splitlines()[-1])
    else:
        raise ValueError(part)
