# Cypher execution plans and performance diagnosis

## Printed listings

- ch17/lesson.py · 17.1
- ch17/lesson.py · 17.2
- ch17/lesson.py · 17.3
- ch17/lesson.py · 17.4

## Standalone start

From the activated lab root, use an unused run name.

    python lab.py start 17 --run fresh17

Begin with `python lab.py run 17.1 --run fresh17`. Work in section order. Stop this database when you finish or keep it running if the next section calls for it.

## Reading Figure 17.2

In the 17.2 output find Argument (32 rows) and Expand(All) (259).
Count the offers per incoming supplier across that step. Compare the 259 rows
with Unwind and then the final filter. The measured hit counts apply only to
the given queries and recorded database version.
