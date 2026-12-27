MATCH (:Site {id:'S1'})-[:SUPPLIES]->(m:Module)
RETURN m.id AS module
ORDER BY module
