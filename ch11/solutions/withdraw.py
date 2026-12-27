"""Locate the sentence that withdraws an earlier notice.
Book: Chapter 11, section 11.2
Run: python ch11/solutions/withdraw.py
"""
text = "N2 replaces N1. Plant A withdraws the pause announced in N1."
quote = "Plant A withdraws the pause announced in N1."
start = text.index(quote)
assert text[start:start + len(quote)] == quote
print("withdraws=N1", "source=N2/v1", (start, start + len(quote)))
