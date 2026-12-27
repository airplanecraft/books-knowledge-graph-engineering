CREATE (a:Plant {id:'A', name:'Alder'}),
       (p:Part {id:'P7', name:'Sleeve'}),
       (a)-[:SUPPLIES {slip:'31', day:'2026-04-02'}]->(p),
       (a)-[:SUPPLIES {slip:'32', day:'2026-04-05'}]->(p),
       (x:Shipment {source:'Dock', id:'31', day:'2026-04-02'}),
       (y:Shipment {source:'Dock', id:'32', day:'2026-04-05'}),
       (z:Shipment {source:'Annex', id:'31', day:'2026-04-08'}),
       (a)-[:DISPATCHED]->(x), (x)-[:CARRIED]->(p),
       (a)-[:DISPATCHED]->(y), (y)-[:CARRIED]->(p)
