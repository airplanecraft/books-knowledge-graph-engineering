# Your first knowledge graph query

From the companion root, run `python lab.py start 1 --run first`.
Open the reported local Browser address, sign in with the run's own settings, and check the marker.

| File | Listing or section | Run in Neo4j Browser |
|---|---|---|
| first.cypher | 1.1 | Submit once to create the two chains. |
| query-a.cypher | 1.2 | Read the chain starting at A. |
| query-b.cypher | Section 1.3 | Check the edited starting plant. |
| solo.cypher | Section 1.4 | Worked write for a fresh solo run. |
| solo-query.cypher | Section 1.4 | Worked read, ordered by order identifier. |
| key.txt | Section 1.4 | Compare in Terminal after writing the independent answer. |

The first supply sheet associates A with P7 and O1. Exercise references are in `solutions/`.

## Reopen first for exercise 1.1

From the companion root, resume the stopped run that holds the two supply chains.

```sh
source .venv/bin/activate
python lab.py resume --run first
```

Open the Browser address printed by this command. Choose `bolt://` under Protocol and paste the host and port from the new Bolt address into Connection URL. Use database user `neo4j` and the password from `runs/first/.env`, then select Connect. With database `neo4j` selected, run this check.

```cypher
MATCH (m:Lab) RETURN m.name AS lab
```

Look for `first` in the `lab` column before submitting your paper query. After checking the result, stop that run from Terminal.

```sh
python lab.py stop --run first
```
