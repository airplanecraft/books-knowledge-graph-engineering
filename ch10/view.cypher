MATCH (m:K10Map {version: $version})-[:IDENTIFIES]->(r:K10Record)
MATCH (r)-[:REPORTS]->(f:K10Fact)
WITH m, r, f ORDER BY r.key
RETURN m.canonical AS factory, f.id AS fact, collect(r.key) AS sources
ORDER BY factory, fact
