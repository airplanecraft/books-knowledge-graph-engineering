MATCH (a:Plant)-[:DISPATCHED]->(s:Shipment)-[:CARRIED]->(p:Part)
RETURN a.id AS plant, s.source AS source, s.id AS slip, p.id AS part
ORDER BY source, slip
