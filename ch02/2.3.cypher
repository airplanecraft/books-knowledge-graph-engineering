MATCH (s:Shipment {id:'31'})
RETURN s.source AS source, s.id AS slip, s.day AS shipped
ORDER BY source
