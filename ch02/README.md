# Modeling events and business identifiers

From the repository root, start the chapter with `python lab.py start 2 --run demo` if the run has not been created. Closing Terminal leaves Neo4j running. Return to the repository root, activate the environment and use `python lab.py info --run demo` for its current addresses. After stopping Neo4j with `python lab.py stop --run demo`, restart it with `python lab.py resume --run demo`. Open the newly printed Browser address and connect to the newly printed Bolt address, since either port can change. The lab loads the chapter's seed into its own local Neo4j database.

Read and run each of the four numbered query files in Browser. For each section, copy its query to the same filename in `runs/demo/manual/` and submit it from the repository root with the matching section number, for example `python lab.py run 2.1 --run demo`.

The seed has parallel representations of two Dock dispatches. It also contains an Annex slip whose plant and part are unknown. Keep these representations separate when counting dispatches.

Open `ch02/solutions/issuer.cypher` in the Browser query editor after trying exercise 1. Change Annex to Dock to look up the second office's record. For exercise 2 run `python ch02/solutions/stints.py` from the repository root.

| Query | Listing | Result to inspect |
|---|---|---|
| `2.1.cypher` | 2.1 | One row per slip |
| `2.2.cypher` | 2.2 | Dispatch day on each supply relationship |
| `2.3.cypher` | 2.3 | Two issuers of slip 31 |
| `2.4.cypher` | 2.4 | One path through each Dock shipment |
