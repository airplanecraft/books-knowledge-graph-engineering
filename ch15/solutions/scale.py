"""Check the effect of scaling the supplied document coordinates.
Book: Chapter 15, section 15.4
Run: python ch15/solutions/scale.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lesson import cosine

assert cosine((1, 1), (2, 1)) == cosine((1, 1), (4, 2))
assert cosine((1, 1), (0, 0)) is None
print("Scaling leaves the score unchanged. The zero vector has no score.")
