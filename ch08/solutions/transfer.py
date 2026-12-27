"""Check the transfer example.
Book: Chapter 8, section 8.1
Run: python ch08/solutions/transfer.py
"""
from datetime import date

# Both notices cover the same entry and field. An absent end means open-ended.
rows = [
    ("N8", "Harbor", date(2026, 6, 1), None, date(2026, 6, 2)),
    ("N9", "Harbour", date(2026, 6, 1), None, date(2026, 6, 6)),
]
business = date(2026, 6, 3)
for cutoff, expected in [(date(2026, 6, 4), "N8"), (date(2026, 6, 7), "N9")]:
    visible = [row for row in rows if row[2] <= business
               and (row[3] is None or business < row[3]) and row[4] <= cutoff]
    winner = max(visible, key=lambda row: row[4])
    assert winner[0] == expected
    print(cutoff, winner[1], winner[0])
