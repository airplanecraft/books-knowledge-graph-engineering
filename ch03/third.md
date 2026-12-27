# Direct entry to Chapter 3

From the root with the virtual environment active, run the following line only for a new instance.

    python lab.py start 3 --run third

If third exists, use python lab.py info --run third while running or python lab.py resume --run third after stopping. Check the marker. Run only the matching pair after each Browser query.

## Section 3.1

    cp ch03/3.1.cypher runs/third/manual/3.1.cypher
    python lab.py run 3.1 --run third

## Section 3.2

    cp ch03/3.2.cypher runs/third/manual/3.2.cypher
    python lab.py run 3.2 --run third

## Section 3.3

    cp ch03/3.3.cypher runs/third/manual/3.3.cypher
    python lab.py run 3.3 --run third

## Section 3.4

    cp ch03/3.4.cypher runs/third/manual/3.4.cypher
    python lab.py run 3.4 --run third

## Exercise 3.2

From the root, make one working copy before editing. Repeating this command replaces your edits.

    cp ch03/ledger.csv runs/third/split.csv

Edit the copy and save it. Check your prediction with the following command.

    python ch03/check.py runs/third/split.csv

When you finish the exercises, stop this instance.

    python lab.py stop --run third
