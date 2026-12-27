MATCH (a:Plant)-[s:SUPPLIES]->(p:Part)
RETURN s.slip AS slip, a.id AS plant, p.id AS part
ORDER BY slip
