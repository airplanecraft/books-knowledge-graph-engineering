MATCH (a:Claim20)-[r:CLAIM20_LINK]->(b:Claim20)
RETURN a.id, r.source, b.id ORDER BY r.source
