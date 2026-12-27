"""Find a lost offer in a candidate result.
Book: Chapter 17, section 17.4
Run: python ch17/solutions/duplicates.py
"""
from collections import Counter

original = Counter([0, 0, 1])
revised = Counter([1, 1, 0])
assert set(original) == set(revised)
assert original.total() == revised.total()
assert original != revised
print("missing", dict(original - revised), "extra", dict(revised - original))
