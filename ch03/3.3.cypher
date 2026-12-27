MATCH path = (:Site {id:'S1'})-[:SUPPLIES]->(:Module)-[:FEEDS]->(:Product)
      -[:ON_ORDER]->(o:Purchase)
OPTIONAL MATCH (o)-[:HAS_PAYMENT]->(t:Payment)
RETURN count(DISTINCT path) AS paths, count(*) AS rows,
       count(DISTINCT o) AS purchases,
       sum(t.cents) AS joinedCents, sum(DISTINCT t.cents) AS uniqueAmountCents
