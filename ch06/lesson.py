"""Reconcile component mass from two source systems.
Book: Chapter 6, section 6.1
Run: python lab.py run 6.1 --run demo
"""
import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

DATA = Path(__file__).with_name("data")
FIELDS = ("id", "supplier", "product", "order", "quantity", "unit")
COLUMNS = {
    "supplier": ("line", "supplier", "product", "order", "quantity", "unit"),
    "warehouse": ("ticket", "vendor", "sku", "purchase", "mass", "measure"),
}


def read_rows():
    with (DATA / "supplier.csv").open(newline="", encoding="utf-8") as stream:
        sources = {"supplier": list(csv.DictReader(stream))}
    sources["warehouse"] = json.loads((DATA / "warehouse.json").read_text())
    rows = []
    # region: map
    for source, records in sources.items():
        for record in records:
            row = {name: record[column]
                   for name, column in zip(FIELDS, COLUMNS[source])}
            rows.append(dict(row, source=source))
    # endregion
    return rows


def kilograms(quantity, unit):
    # region: convert
    factors = {"g": Decimal("0.001"), "kg": Decimal("1")}
    if unit not in factors:
        raise ValueError("missing or unknown unit")
    try:
        amount = Decimal(quantity)
    except InvalidOperation as exc:
        raise ValueError("invalid quantity") from exc
    if not amount.is_finite() or amount <= 0:
        raise ValueError("invalid quantity")
    return format(amount * factors[unit], "f")
    # endregion


def classify(rows, products, confirmed_units):
    accepted, held = [], []
    for row in rows:
        unit = confirmed_units.get(row["id"], row["unit"]) if row["source"] == "supplier" else row["unit"]
        try:
            mass = kilograms(row["quantity"], unit)
            if row["product"] not in products:
                raise ValueError("unknown product")
            if row["supplier"] != "A" or row["order"] != "O1":
                raise ValueError("unknown supplier or order")
        except ValueError as exc:
            held.append(dict(row, reason=str(exc)))
        else:
            accepted.append(dict(row, applied_unit=unit, kg=mass))
    return accepted, held


def key(row):
    return row["source"], row["id"]


def reconcile(accepted, held):
    manifest = json.loads((DATA / "delivery.json").read_text())
    expected = Counter((source, ident) for source, ids in manifest.items() for ident in ids)
    observed = Counter(key(row) for row in accepted + held)
    if expected != observed or any(n != 1 for n in expected.values()):
        raise ValueError(f"missing={list((expected-observed).elements())} extra={list((observed-expected).elements())}")


def save(folder, filename, value):
    (folder / filename).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def run(part, folder, driver):
    rows = read_rows()
    accepted, held = classify(rows, {"P7"}, {})
    if part == 1:
        assert rows[0]["supplier"] == rows[2]["supplier"] == "A"
        for source in COLUMNS:
            selected = [row["id"] for row in rows if row["source"] == source]
            print(source, *selected)
    elif part == 2:
        for row in (rows[0], rows[2]):
            mass = kilograms(row["quantity"], row["unit"])
            print(row["id"], row["quantity"], row["unit"], "=", mass, "kg")
        assert Decimal(accepted[0]["kg"]) == Decimal("0.750")
    elif part == 3:
        reconcile(accepted, held)
        save(folder, "ch06-initial.json", {"accepted": accepted, "held": held})
        assert {row["id"] for row in held} == {"S2", "W2"}
        for row in held:
            print(row["id"], row["reason"])
        print(f"received={len(rows)} accepted={len(accepted)} held={len(held)}")
    elif part == 4:
        release = json.loads((DATA / "release.json").read_text())
        products = {"P7", *release["registered_products"]}
        accepted, held = classify(rows, products, release["supplier_unit_confirmation"])
        reconcile(accepted, held)
        save(folder, "ch06-replayed.json", {"accepted": accepted, "held": held})
        total = sum(Decimal(row["kg"]) for row in accepted)
        assert len(accepted) == 4 and not held and total == Decimal("2.750")
        print(f"received={len(rows)} accepted={len(accepted)} held={len(held)}")
        print(f"component mass={total} kg")
    else:
        raise ValueError("section must be 1 through 4")
