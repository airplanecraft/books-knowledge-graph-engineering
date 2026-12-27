"""Check the boundaries between shared runs and independent projects.
Book: Chapter 4, section 4.1
Run: python -m unittest discover -s tests -p test_route.py
"""
import unittest
from workflow import next_step

class Route(unittest.TestCase):
    def test_transitions(self):
        for n in range(4,21):
            self.assertEqual(next_step(f"{n}.1"),f"{n}.2")
            self.assertEqual(next_step(f"{n}.4"),f"{n+1}.1" if n<18 else "complete")
        for bad in ("19.5","21.1","0.4","4.0","4.11","complete"):
            with self.assertRaises(SystemExit):
                next_step(bad)
