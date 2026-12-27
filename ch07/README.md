# Chapter 7

From the companion root use the active Python environment and running demo database.

```sh
python lab.py run 7.1 --run demo
python lab.py run 7.2 --run demo
python lab.py run 7.3 --run demo
python lab.py run 7.4 --run demo
```

The last command saves the graph in runs/demo/events.ttl. Keep it for the next chapters. The companion copy events.ttl provides a fixed input for the date experiment. Ch07Shipment is the chapter's Neo4j node label. The solutions run independently from the repository root.

```sh
python ch07/solutions/postings.py
python ch07/solutions/missing.py
```

## Printed listings

- ch07/lesson.py · 7.1
- ch07/lesson.py · 7.2
- ch07/lesson.py · 7.3
- ch07/lesson.py · 7.4
- ch07/lesson.py · 7.5

## Standalone start

From the activated lab root, use an unused run name.

    python lab.py start 7 --run fresh7

Begin with `python lab.py run 7.1 --run fresh7`. Work in section order. Stop this database when you finish or keep it running if the next section calls for it.
