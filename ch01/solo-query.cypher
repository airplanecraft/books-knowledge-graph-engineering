MATCH (:Plant {id:'D'})-[:SUPPLIES]->(part:Part)
      -[:FOR_ORDER]->(order:Order)
RETURN part.id AS part, order.id AS order_id
ORDER BY order_id
