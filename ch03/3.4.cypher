MATCH (:Site {id:'S1'})-[:SUPPLIES]->(:Module)-[:FEEDS]->(:Product)
      -[:ON_ORDER]->(:Purchase)-[:HAS_PAYMENT]->(t:Payment)
WITH DISTINCT t
RETURN count(t) AS payments, sum(t.cents) AS paidCents
