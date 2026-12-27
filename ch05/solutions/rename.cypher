// Book: Chapter 5, exercise 1
// Run each statement separately in the named run's Neo4j Browser.
MERGE (b:ImportBuyer {id:'EX5A'}) SET b.name='Bay Motors';
MERGE (b:ImportBuyer {id:'EX5A'}) SET b.name='Bay Electric';
MATCH (b:ImportBuyer {id:'EX5A'}) RETURN count(b) AS buyers, collect(b.name) AS names;
