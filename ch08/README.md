# Dock evidence

From the repository root run `python lab.py run 8.1 --run demo`, then repeat for 8.2 through 8.4. The run folder supplies events.ttl. A direct start uses `python lab.py start 8 --run fresh8` and the run name fresh8 throughout. The four steps read the immutable source dock.csv. The last step writes assertions.ttl in the run folder. The included assertions.ttl serves as a standalone snapshot for exercises and direct starts in the following chapter.

Run the reference exercises with `python ch08/solutions/boundary.py` and `python ch08/solutions/transfer.py`.

## Printed listings

- ch08/lesson.py · 8.1
- ch08/lesson.py · 8.2
- ch08/lesson.py · 8.3
- ch08/lesson.py · 8.4

## Standalone start

From the activated lab root, use an unused run name.

    python lab.py start 8 --run fresh8

Begin with `python lab.py run 8.1 --run fresh8`. Work in section order. Stop this database when you finish or keep it running if the next section calls for it.
