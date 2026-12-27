CREATE
  (:Plant {id:'A'})-[:SUPPLIES]->(:Part {id:'P7'})
    -[:FOR_ORDER]->(:Order {id:'O1'}),
  (:Plant {id:'B'})-[:SUPPLIES]->(:Part {id:'P8'})
    -[:FOR_ORDER]->(:Order {id:'O2'})
