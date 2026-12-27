"""Check that byte-level package receipts catch a modified policy.
Book: Chapter 19, section 19.4
Run: python ch19/solutions/receipt.py
"""
from hashlib import sha256
from pathlib import Path

policy = (Path(__file__).resolve().parents[1]/"data/policy.json").read_bytes()
receipt = sha256(policy).digest()
assert sha256(policy + b" ").digest() != receipt
print("Modified bytes rejected")
