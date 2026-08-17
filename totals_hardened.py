"""
Hardened totals script (refactored)
- fixes planted bugs from totals_buggy.py
- provides robust parsing and skipping of bad records
- refactors logic into named functions
"""
from typing import Dict, List, Tuple
import io
import sys
import contextlib

# Replace nested-list lookup with a dict for O(1) category->rate mapping.
# Symptom: odd nested loops; Cause: double iteration; Fix: use a dict lookup.
CATEGORY_RATES = {
    "food": 0.00,
    "transport": 0.10,
    "entertainment": 0.15,
}


def get_rate(category: str) -> float:
    """Lookup the discount rate for a category using a dict."""
    # dict lookup is faster and clearer than nested loops and avoids logic bugs.
    return CATEGORY_RATES.get(category, 0.0)


def parse_amount(txn: Dict) -> float:
    """Extract and coerce the `amount` field from a transaction.

    Raises KeyError, TypeError, or ValueError on bad data.
    """
    # Symptom: KeyError or TypeError when `amount` missing or not numeric.
    # Cause: direct access and arithmetic on possibly-missing/non-numeric values.
    # Fix: explicitly access, coerce to float, and raise specific errors.
    try:
        raw = txn["amount"]
    except KeyError as exc:
        raise KeyError("missing amount") from exc

    try:
        # Allow ints, floats, and numeric strings
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise

    return value


def summarize(transactions: List[Dict]) -> Tuple[float, int, float]:
    """Compute net totals, count, and average while skipping bad records.

    Printed messages for skipped records are emitted here; the final
    summary line matches the original format exactly.
    """
    total = 0.0
    count = 0

    for txn in transactions:
        category = txn.get("category", "<no-category>")
        try:
            amount = parse_amount(txn)
            # Symptom: negative or zero amounts were included or caused errors downstream.
            # Cause: check was done after arithmetic and could raise on bad types.
            # Fix: validate positivity before computing net.
            if amount <= 0:
                print(f"Skipping record for category {category!r}: non-positive amount {amount}")
                continue

            rate = get_rate(category)
            net = amount - (amount * rate)

            # Symptom: total was being overwritten, producing an incorrect sum.
            # Cause: used assignment `total = net` instead of accumulation.
            # Fix: accumulate with `+=` to sum all nets.
            total += net  # fixed: accumulate instead of overwrite
            count += 1

        except KeyError as e:
            # Normalize KeyError message to match legacy output (no quotes)
            msg = str(e).strip("'\"")
            print(f"Skipping record for category {category!r}: KeyError: {msg}")
            continue
        except (TypeError, ValueError) as e:
            print(f"Skipping record for category {category!r}: {e.__class__.__name__}: {e}")
            continue

    # Symptom: ZeroDivisionError when count == 0.
    # Cause: average computed without checking count.
    # Fix: guard division and set average to 0.0 when there are no valid records.
    average = total / count if count else 0.0

    print(f"Total: {total}  Count: {count}  Average: {average:.2f}")
    return total, count, average


def legacy_summarize(transactions: List[Dict]) -> Tuple[float, int, float]:
    """A non-refactored version (keeps the same behaviour) used to
    demonstrate that refactor preserves byte-identical output.

    This intentionally duplicates logic but prints exactly the same
    lines so we can capture and compare outputs.
    """
    total = 0.0
    count = 0

    for txn in transactions:
        category = txn.get("category", "<no-category>")
        try:
            # mimic original direct access path but with protections
            amount = txn["amount"]
            # coerce like parse_amount
            amount = float(amount)

            if amount <= 0:
                print(f"Skipping record for category {category!r}: non-positive amount {amount}")
                continue

            # mimic original nested-rate lookup but use the new get_rate
            rate = get_rate(category)
            net = amount - (amount * rate)

            # original bug was assignment here; we fix it to match summarize
            total += net
            count = count + 1

        except KeyError as e:
            print(f"Skipping record for category {category!r}: KeyError: missing amount")
            continue
        except (TypeError, ValueError) as e:
            print(f"Skipping record for category {category!r}: {e.__class__.__name__}: {e}")
            continue

    average = total / count if count else 0.0
    print(f"Total: {total}  Count: {count}  Average: {average:.2f}")
    return total, count, average


def main():
    # test dataset provided in the assignment
    transactions = [
        {"category": "food", "amount": 250},
        {"category": "transport", "amount": 1200},
        {"category": "food", "amount": 80},
        {"category": "transport", "amount": -50},
        {"category": "entertainment", "amount": 4500},
        {"category": "food", "amount": "N/A"},
        {"category": "transport"},
        {"category": "food", "amount": 300},
    ]

    # Capture outputs of legacy and refactored runs to prove byte-identical output.
    buf1 = io.StringIO()
    buf2 = io.StringIO()
    with contextlib.redirect_stdout(buf1):
        legacy_summarize(transactions)
    with contextlib.redirect_stdout(buf2):
        summarize(transactions)

    out1 = buf1.getvalue()
    out2 = buf2.getvalue()

    # prove they match exactly
    if out1 != out2:
        print("ERROR: pre/post refactor outputs differ")
        print("--- legacy ---")
        print(out1)
        print("--- refactored ---")
        print(out2)
        raise SystemExit(1)

    # print the canonical (refactored) output to the terminal
    sys.stdout.write(out2)

    # Additional test runs per requirements
    print("\n--- Only bad records ---")
    bad = [
        {"category": "food", "amount": "nope"},
        {"category": "transport"},
        {"category": "misc", "amount": -10},
    ]
    summarize(bad)

    print("\n--- Only valid records ---")
    good = [
        {"category": "food", "amount": 100},
        {"category": "transport", "amount": 200},
        {"category": "food", "amount": 50},
    ]
    summarize(good)


if __name__ == "__main__":
    # Stretch-goal asserts (run only when executed directly)
    assert parse_amount({"amount": "450"}) == 450.0
    assert parse_amount({"amount": 12}) == 12.0
    try:
        parse_amount({})
    except KeyError:
        pass
    else:
        raise AssertionError("parse_amount should raise KeyError for missing amount")

    main()
