"""Read the same two orders from a table.
Book: Chapter 1, section 1.3
Run: python ch01/compare.py
"""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE sheet(plant TEXT, part TEXT, order_id TEXT)")
db.executemany("INSERT INTO sheet VALUES(?,?,?)", [("A","P7","O1"),("B","P8","O2")])
for plant in ("A","B"):
    rows = db.execute("SELECT part, order_id FROM sheet WHERE plant=?", (plant,))
    for part, order_id in rows:
        print(plant, part, order_id)
db.close()
