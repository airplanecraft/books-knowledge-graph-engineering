MATCH path = (:Site {id:'S1'})-[:SUPPLIES|FEEDS*1..1]->(item)
OPTIONAL MATCH (item)-[:ON_ORDER]->(o:Purchase)
RETURN item.id AS item, length(path) AS hops, o.id AS purchase
ORDER BY hops, item, purchase
