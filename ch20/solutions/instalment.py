"""Calculate a revised claim after an additional instalment.
Book: Chapter 20, section 20.3
Run: python ch20/solutions/instalment.py
"""
ledger = {"T1": ("H1",100), "T2": ("H2",100)}
revised = {**ledger, "T3": ("H2",100)}
assert len(ledger) == 2
print(sorted(revised), sum(c for _,c in revised.values()),
      sum(c for who,c in revised.values() if who == "H2"))
