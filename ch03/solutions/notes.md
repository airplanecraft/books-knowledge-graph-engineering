# Counting after a change

The one-hop query returns M1 and M2 at length one. Neither has its own purchase link, so the optional match retains each row with a null purchase. Products are two steps away. In the original payment query, count(*) counts five rows. Counting t skips the row with no payment and gives four.

Use python ch03/check.py ch03/solutions/split.csv from the root. Three payment records sum to 1400 cents. The graph still holds two payment nodes. Even though their total agrees with the new ledger, the identifiers and payment count disagree.
