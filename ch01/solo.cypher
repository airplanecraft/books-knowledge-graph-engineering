CREATE (c:Plant {id:'C'}), (d:Plant {id:'D'}),
       (p:Part {id:'P4'}), (q:Part {id:'P6'}),
       (o:Order {id:'O8'}), (z:Order {id:'O9'}),
       (c)-[:SUPPLIES]->(p)-[:FOR_ORDER]->(o),
       (d)-[:SUPPLIES]->(q)-[:FOR_ORDER]->(z),
       (d)-[:SUPPLIES]->(p)
