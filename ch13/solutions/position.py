"""Check competing IDs at one position.
Book: Chapter 13, section 13.1
Run: python ch13/solutions/position.py
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ch13.lesson import receive, seed

with sqlite3.connect(':memory:') as db:
    seed(db)
    assert receive(db, (1, 'E1', 'N1')) == 'queued'
    assert receive(db, (1, 'X1', 'N1')) == 'conflict'
    print('inbox', db.execute('SELECT id FROM inbox').fetchone()[0])
    print('conflict', db.execute('SELECT id FROM conflict').fetchone()[0])
