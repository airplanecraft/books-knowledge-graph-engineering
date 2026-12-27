Open the fresh repair run and verify its marker. Submit one statement at a time.

```cypher
CREATE (machine:Machine {id:'M2'})-[:IN_BAY]->(:Bay {id:'B3'}),
       (:Slip {id:'R4'})-[:CONCERNS]->(machine),
       (:Slip {id:'R5'})-[:CONCERNS]->(machine)
```

```cypher
MATCH (:Slip {id:'R5'})-[:CONCERNS]->(machine:Machine)
      -[:IN_BAY]->(bay:Bay)
RETURN machine.id AS machine, bay.id AS bay
```

Both slips concern M2, which is in B3. The slip alone does not establish that anyone completed the repair.
