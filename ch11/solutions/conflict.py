"""Retain competing claims about the same site.
Book: Chapter 11, section 11.4
Run: python ch11/solutions/conflict.py
"""
claims = [
    ("N3", "v1", "NORTH-17", "Plant A paused production.", "confirmed"),
    ("N4", "v1", "NORTH-17", "Plant A did not pause.", "denied"),
]
for notice, version, site, text, state in claims:
    print(site, notice, version, (0, len(text)), state)
assert len({claim[0] for claim in claims}) == 2
