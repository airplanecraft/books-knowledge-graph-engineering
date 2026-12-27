"""Check historical citations under a revised current permission.
Book: Chapter 18, section 18.4
Run: python ch18/solutions/roles.py
"""
history = [(4, "red"), (5, "blue"), (6, "green")]
grants = {"reviewer": {"red", "green"}}
for cutoff, source in history:
    citation = source if source in grants["reviewer"] else "hidden"
    print(cutoff, citation)
