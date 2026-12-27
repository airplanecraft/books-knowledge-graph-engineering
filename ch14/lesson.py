"""Build an evidence-scoped view before answering an exposure question.
Book: Chapter 14, section 14.1
Run: python lab.py run 14.1 --run demo
"""
from collections import defaultdict
from dataclasses import dataclass

# Each row names all documents necessary to establish one fact.
NODES = {node: {"Directory"} for node in ("A", "P7", "M1", "M2", "O1")}
EDGES = (
    ("A", "P7", {"Supply"}),
    ("P7", "M1", {"BOM"}),
    ("P7", "M2", {"Annex"}),
    ("M1", "O1", {"Orders"}),
    ("M2", "O1", {"Orders"}),
)
START = {"N1", "Mapping"}
BASIC = frozenset({"Directory", "Supply", "BOM", "Orders", "N1", "Mapping"})


@dataclass(frozen=True)
class Grant:
    version: int
    sources: frozenset


def current(principal, policies):
    return policies.get(principal, Grant(0, frozenset()))


def view(sources, nodes=NODES):
    # region: projection
    visible = {node for node, proof in nodes.items() if proof <= sources}
    links = defaultdict(list)
    for tail, head, proof in EDGES:
        if tail in visible and head in visible and proof <= sources:
            links[tail].append(head)
    starts = ["A"] if "A" in visible and START <= sources else []
    return visible, links, starts
    # endregion


def answer(sources, nodes=NODES):
    visible, links, starts = view(sources, nodes)
    paths = []
    pending = [(start,) for start in starts]
    while pending:
        path = pending.pop()
        if path[-1] == "O1":
            paths.append(path)
            continue
        pending.extend(path + (head,) for head in links[path[-1]] if head not in path)
    return sorted(paths), sorted({path[-1] for path in paths})


def lookup(principal, policies, cache):
    # region: key
    grant = current(principal, policies)
    if not grant.sources:
        return "denied", ([], [])
    key = (principal, grant.version, grant.sources, "exposed-open-orders",
           "2026-04-03", "2026-04-04", "mapping-v2", "fixture-1")
    if key in cache:
        return "hit", cache[key]
    result = answer(grant.sources)
    cache[key] = result
    return "miss", result
    # endregion


def run(part, folder, driver):
    policies = {"buyer": Grant(1, BASIC), "planner": Grant(1, BASIC | {"Annex"})}
    if part == 1:
        for name in ("buyer", "planner", "unknown"):
            grant = current(name, policies)
            print(name, "sources=" + (",".join(sorted(grant.sources)) or "none"))
        assert not current("unknown", policies).sources
    elif part == 2:
        for name, expected in (("planner", 2), ("buyer", 1)):
            paths, orders = answer(current(name, policies).sources)
            assert len(paths) == expected and orders == ["O1"]
            print(name, " | ".join(">".join(p) for p in paths), "orders=O1")
        assert answer(BASIC - {"Mapping"}) == ([], [])
    elif part == 3:
        cache = {}
        for name, expected, count in (("planner", "miss", 2), ("buyer", "miss", 1),
                                      ("buyer", "hit", 1)):
            status, (paths, orders) = lookup(name, policies, cache)
            assert (status, len(paths), len(orders)) == (expected, count, 1)
            print(name, status, "paths=" + str(len(paths)), "orders=" + str(len(orders)))
    elif part == 4:
        cache = {}
        for version, sources, expected in ((1, BASIC | {"Annex"}, 2), (2, BASIC, 1),
                                            (3, BASIC - {"N1"}, 0)):
            policies["planner"] = Grant(version, sources)
            status, (paths, orders) = lookup("planner", policies, cache)
            assert status == "miss" and len(paths) == expected
            print(f"v{version}", status, f"paths={len(paths)} orders={len(orders)}")
        del policies["planner"]
        assert lookup("planner", policies, cache) == ("denied", ([], []))
        print("current policy missing: denied")
    else:
        raise ValueError(part)
