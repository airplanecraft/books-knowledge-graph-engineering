"""Locate an active claim payment after its last support is withdrawn.
Book: Chapter 20, section 20.4
Run: python ch20/solutions/support.py
"""
active = {"T1"}
supports = {"E1":"T1"}
visible = {p for s,p in supports.items() if s != "E1"}
print("active", sorted(active), "supported", sorted(visible))
print("Inspect missing support for", sorted(active-visible))
