MATCH (:Order {id:'O2'})<-[:FOR_ORDER]-(part:Part)
      <-[:SUPPLIES]-(plant:Plant)
RETURN part.id AS part, plant.id AS plant
