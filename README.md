# python-totals-hardened

Hardened totals script for categorized transactions. This project fixes five bugs in the provided `totals_buggy.py`, adds robust error handling, and refactors the code into named functions.

## What was broken and how it was fixed

- Fixed inefficient and confusing nested lookup in `get_rate` by replacing it with a dictionary lookup for O(1) access.
- Wrapped amount parsing in `parse_amount` to catch `KeyError`, `TypeError`, and `ValueError` so bad records are reported and skipped.
- Validated non-positive amounts before arithmetic and skipped them with a clear message.
- Corrected `total = net` to `total += net` so amounts accumulate instead of overwriting the total.
- Guarded division for the average to avoid `ZeroDivisionError` when no valid records remain.

Each fix includes a one-line comment in `totals_hardened.py` describing the symptom, cause, and fix.

## Files

- `python-totals-hardened/totals_buggy.py` - original buggy starter (kept as-is)
- `python-totals-hardened/totals_hardened.py` - fixed, refactored, and tested solution

## How to run

From the repository root run:

```bash
python python-totals-hardened/totals_hardened.py
```

## Sample output (mixed valid + bad records)

This is terminal output captured when running the script:

```
Skipping record for category 'transport': non-positive amount -50.0
Skipping record for category 'food': ValueError: could not convert string to float: 'N/A'
Skipping record for category 'transport': KeyError: missing amount
Total: 5535.0  Count: 5  Average: 1107.00

--- Only bad records ---
Skipping record for category 'food': ValueError: could not convert string to float: 'nope'
Skipping record for category 'transport': KeyError: missing amount
Skipping record for category 'misc': non-positive amount -10.0
Total: 0.0  Count: 0  Average: 0.00

--- Only valid records ---
Total: 330.0  Count: 3  Average: 110.00
```

## Tests / Assertions

The script includes a few `assert` checks that run only when executed directly:

- `assert parse_amount({"amount": "450"}) == 450.0`
- `assert parse_amount({"amount": 12}) == 12.0`
- `parse_amount({})` must raise `KeyError`

These validate parsing behaviour and will fail if regressions are introduced.


## Notes

If you need to publish the repository from this environment, I resolved merge conflicts locally; run these commands to finish pushing if the remote already had content:

```bash
cd python-totals-hardened
git add README.md
git rebase --continue
git push -u origin main
```

Or to avoid rebasing you can merge and push:

```bash
git merge --no-edit origin/main
git push -u origin main
```

If you prefer I can finish the rebase and push for you here; tell me how you want conflicts handled.
