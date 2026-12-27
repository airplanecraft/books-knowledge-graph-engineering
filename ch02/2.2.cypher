MATCH (a:Plant)-[s:SUPPLIES]->(p:Part)
RETURN s.slip AS slip, s.day AS shipped, a.name AS plant
ORDER BY slip
