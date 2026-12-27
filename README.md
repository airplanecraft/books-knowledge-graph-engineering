# Knowledge Graph Engineering, Step by Step

Eric W · December 2026 · English edition · MIT

[Companion repository](https://github.com/airplanecraft/books-knowledge-graph-engineering). Keep this edition of the files together.

Use an Apple silicon Mac with Python 3.11.9. In Terminal, enter the extracted kg-lab folder. Allow several GB of free space. Setup downloads and checks Neo4j Community 5.26.35 and Amazon Corretto 21.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python lab.py setup
    python lab.py doctor
    python lab.py start 1 --run first

Open the printed Browser address. Select bolt:// and enter the host and port shown on the Bolt line. User neo4j. Read the generated password in runs/first/.env locally. Never share .env, .cache or runs. Check the marker with MATCH (m:Lab) RETURN m.name AS lab before writing. Run only trusted lab files. This is a practice instance with a local administrator account.

1. [Trace a plant to an order](ch01/README.md)
2. [Model shipments](ch02/README.md)
3. [Check paths against payments](ch03/README.md)

Stop with python lab.py stop --run first. To reopen, activate the environment and use python lab.py resume --run first. Reconnect using the new addresses. To inspect saved settings use python lab.py info --run first. Start under a new name for a clean run. Stop each instance separately.

Run python lab.py start 2 --run demo for Chapter 2. Put your query in runs/demo/manual/2.1.cypher and submit it with python lab.py run 2.1 --run demo. Continue in order. The checker compares returned rows against the supplied query on the same graph. Passing one dataset does not prove general correctness. A successful 2.4 loads Chapter 3 automatically. To start Chapter 3 alone, use python lab.py start 3 --run third and substitute third for demo.

For solution checks run python -m unittest discover -s tests after setup. Tests leave their local instances stopped in separate run folders. See ERRATA.md for feedback.

## Continue or start at a chapter

Work from the root in the activated environment. Check the current step with `python lab.py info --run demo`. Run each section in order. For example, after completing 3.4, stopping the database and resuming it, copy ch04/4.1.csv to runs/demo/manual/4.1.csv and run `python lab.py run 4.1 --run demo`. Sections after Chapter 4 normally run directly. Keep Python assertions enabled.

To work on a single chapter, choose an unused run name, for example `python lab.py start 8 --run fresh8`. Substitute fresh8 for demo in every command. Direct starts prepare the chapter's fixed inputs. They don't recreate all earlier graphs. The direct routes to 10, 12 and 15 have a self-test, for example `python lab.py gate 10`. Each probe stops its own database. Chapters 19 and 20 each require a new run and your own submissions.

The log for a completed Python section is under its section number in the run folder. If an experiment stops mid-write, keep that run for diagnosis. Start the chapter with a new name if the graph and the saved progress disagree. Each run extracts its own database. Budget disk space accordingly.

## Optional Linux and Windows route

The complete procedure was tested on Apple silicon. On Linux or Windows with WSL2, this is an experimental route. Use a Linux shell and its home directory, Python 3.11, venv, tar, curl and a Linux JDK 21. Set JAVA_HOME to that JDK directory, check `"$JAVA_HOME/bin/java" -version`, then follow the same environment and setup commands. On Linux setup downloads Neo4j only. Use the printed localhost address in a browser with access to the same host. Native Windows PowerShell and Windows Java are outside this procedure.

## Local model comparison

The default examples read the supplied examples offline. Two optional commands, `python gateway.py 11.3` and `python gateway.py 16.2`, contact only the local service on port 11434. They require the model digest pinned in gateway.py and log usage to runs/usage.jsonl. Neither command pulls a model or contacts a hosted provider. Check every response before relying on it.

## Chapter directory

1. [Your first knowledge graph query](ch01/README.md)
2. [Modeling events and business identifiers](ch02/README.md)
3. [Paths, counts and sums in Cypher](ch03/README.md)
4. [Domain ontologies and business constraints](ch04/README.md)
5. [Python drivers and idempotent imports](ch05/README.md)
6. [Multi-source integration and reconciliation](ch06/README.md)
7. [RDF modeling and SPARQL queries](ch07/README.md)
8. [Provenance and bitemporal modeling](ch08/README.md)
9. [Checking graph quality with SHACL](ch09/README.md)
10. [Entity resolution and reversible merges](ch10/README.md)
11. [Extracting relationships and verifying evidence](ch11/README.md)
12. [Which orders depend on a paused plant?](ch12/README.md)
13. [Incremental updates and dependency recomputation](ch13/README.md)
14. [Application-level subgraph access control and cache isolation](ch14/README.md)
15. [Entity linking and hybrid retrieval for GraphRAG](ch15/README.md)
16. [Citations, abstention and evaluation in GraphRAG](ch16/README.md)
17. [Cypher execution plans and performance diagnosis](ch17/README.md)
18. [Graph releases, monitoring and recovery](ch18/README.md)
19. [Investigate a supply interruption and hand it over](ch19/README.md)
20. [Identity and payment reconciliation in insurance claims](ch20/README.md)
