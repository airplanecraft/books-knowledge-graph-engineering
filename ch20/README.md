# Fictional claims review

Start at the companion repository root. Run `python lab.py start 20 --run claims` and read the two CSV files in `ch20/data`. Save the four independently prepared JSON submissions in `runs/claims/submission` and execute the section commands from the book in order. The desk ticket is a restricted projection of a simulated case.

After trying the case, use `python ch20/solutions/submit.py claims` to write missing reference submissions. Existing files are preserved. To compare with the exercises, run:

```sh
python ch20/solutions/instalment.py
python ch20/solutions/support.py
```

| Listing | File |
|---|---|
| 20.1 | `audit.cypher` |

## Printed listings

- ch20/audit.cypher · 20.1

## Standalone start

From the activated lab root, use an unused run name.

    python lab.py start 20 --run claims

Prepare your own JSON files in runs/claims/submission using the chapter instructions. Read the reference in ch20/solutions/submit.py only after attempting the work. Begin with `python lab.py run 20.1 --run claims`. Work in section order. Stop this database when you finish or keep it running if the next section calls for it.
