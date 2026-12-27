"""Compare support after withdrawing the other route first.
Book: Chapter 13, section 13.4
Run: python ch13/solutions/middle.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ch13.lesson import rebuild

state = rebuild([(1, 'E1', 'N1'), (2, 'E2', 'S2')])
assert state['paths'] == ['A/M1/Q7'] and state['orders'] == ['O7']
print(state['paths'], state['orders'])
