"""Reconcile a purchase ledger independently of graph paths.
Book: Chapter 3, section 3.4
Run: python ch03/check.py
"""
import argparse
import csv
from pathlib import Path
import sqlite3


def reconcile(source):
    with source.open(newline="", encoding="utf-8") as stream:
        payments = [(r["payment"], r["purchase"], int(r["cents"]))
                    for r in csv.DictReader(stream)]
    database = sqlite3.connect(":memory:")
    try:
        database.execute("CREATE TABLE ledger (payment TEXT PRIMARY KEY, purchase_id TEXT, cents INTEGER)")
        database.executemany("INSERT INTO ledger VALUES (?, ?, ?)", payments)
        # region: reconcile
        return database.execute("""
            SELECT count(*) AS payments, coalesce(sum(cents), 0) AS paidCents
            FROM ledger
            WHERE purchase_id IN ('O1', 'O2')
        """).fetchone()
        # endregion
    finally:
        database.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", nargs="?", type=Path,
                        default=Path(__file__).with_name("ledger.csv"))
    payments, cents = reconcile(parser.parse_args().ledger)
    print(f"payments={payments} paidCents={cents}")
