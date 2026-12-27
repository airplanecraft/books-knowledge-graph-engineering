MATCH (:Plant {id:'A'})-[:SUPPLIES]->(part:Part)
      -[:FOR_ORDER]->(order:Order)
RETURN part.id AS part, order.id AS order_id
