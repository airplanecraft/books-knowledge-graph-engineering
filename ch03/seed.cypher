CREATE (s:Site {id:'S1'}), (a:Module {id:'M1'}), (b:Module {id:'M2'}),
       (p:Product {id:'P1'}), (q:Product {id:'P2'}),
       (x:Purchase {id:'O1'}), (y:Purchase {id:'O2'}),
       (t:Payment {id:'T1', cents:700}), (u:Payment {id:'T2', cents:700}),
       (s)-[:SUPPLIES]->(a), (s)-[:SUPPLIES]->(b),
       (a)-[:FEEDS]->(p), (b)-[:FEEDS]->(p), (a)-[:FEEDS]->(q),
       (p)-[:ON_ORDER]->(x), (q)-[:ON_ORDER]->(y),
       (x)-[:HAS_PAYMENT]->(t), (x)-[:HAS_PAYMENT]->(u)
