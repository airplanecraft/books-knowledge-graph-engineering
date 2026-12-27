# Investigate a supply interruption and hand it over

## Standalone start

From the activated lab root, use an unused run name.

    python lab.py start 19 --run supply

Prepare your own JSON files in runs/supply/submission using the chapter instructions. Read the reference in ch19/solutions/submit.py only after attempting the work. Begin with `python lab.py run 19.1 --run supply`. Work in section order. Use the stop, transfer and resume sequence in 19.4 before the final check.

## Transfer checklist

Keep the submitted logical files. Stop supply before running
`python ch19/transfer.py supply receiving`. Wait for the native restore
confirmation. If a transfer fails after making the native directory, preserve
it under a different unused name before trying another receiver. Recalculate
the manifest if you changed any input. Once the native check succeeds,
resume supply and submit 19.4. Stop supply when it passes.
