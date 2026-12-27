# Procurement worksheets

Use the companion root and the chapter 1 environment. Resume the run stopped at 3.4 with `python lab.py resume --run demo`. For a direct start use `python lab.py start 4 --run fresh4` and replace demo with fresh4 throughout the chapter.

For sections 4.1 through 4.4, copy the corresponding CSV to the run's manual directory, then run the section using lab.py. For example:

```sh
cp ch04/4.1.csv runs/demo/manual/4.1.csv
python lab.py run 4.1 --run demo
```

The last section writes vocabulary.json in the run directory. Stop the instance at the end of 4.4. Keep that directory for chapter 5. Python's standard library performs the worksheet comparisons. The common lab checks the run state.

## Printed listings

- ch04/4.1.csv · 4.1
- ch04/4.2.csv · 4.2
- ch04/4.3.csv · 4.3
- ch04/4.4.csv · 4.4
- ch04/lesson.py · 4.5

## Standalone start

From the activated lab root, use an unused run name.

    python lab.py start 4 --run fresh4

Prepare each CSV under the manual folder before submitting. Begin with `python lab.py run 4.1 --run fresh4`. Work in section order. Stop this database when you finish or keep it running if the next section calls for it.
