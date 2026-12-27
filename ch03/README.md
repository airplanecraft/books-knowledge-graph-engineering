# Paths, counts and sums in Cypher

Run from the companion repository root. Continue with the active demo run after section 2.4, or start a new chapter 3 run as described in section 3.1.

| File | Listing | Purpose |
|---|---|---|
| ch03/3.1.cypher | 3.1 | Find modules supplied directly by S1. |
| ch03/3.2.cypher | 3.2 | Follow one or two relationships and retain missing purchases. |
| ch03/3.3.cypher | 3.3 | Compare routes, purchases, joined rows and amounts. |
| ch03/3.4.cypher | 3.4 | Count each payment once. |
| ch03/check.py | 3.5 | Reconcile payments with SQLite using python ch03/check.py. |

The lab loads seed.cypher when it prepares the chapter. The SQLite check reads ledger.csv independently. The solutions directory contains an exact-hop query and a modified ledger for the exercises. Run the modified ledger with `python ch03/check.py ch03/solutions/split.csv`.

## Exercise 3.2

From the root, make one working copy before editing. Repeating this command replaces your edits.

    cp ch03/ledger.csv runs/demo/split.csv

Edit the copy and save it. Check your prediction with the following command.

    python ch03/check.py runs/demo/split.csv

When you finish the exercises, stop this instance.

    python lab.py stop --run demo
