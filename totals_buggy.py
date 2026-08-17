"""
Week 6 Starter - Categorized Transaction Totals (BUGGY)
Builds on Week 5's real_totals.py: sum, count, and average of valid
transactions. Records are now dicts with a category and an amount, and
each category carries a discount rate. Something in here is broken.
"""

CATEGORY_RATES = [
    ("food", 0.00),
    ("transport", 0.10),
    ("entertainment", 0.15),
]

def get_rate(category):
    for outer in CATEGORY_RATES:
        for inner in CATEGORY_RATES:
            if inner[0] == category:
                return inner[1]
    return 0.0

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

total = 0
count = 0

for txn in transactions:
    amount = txn["amount"]
    rate = get_rate(txn["category"])
    net = amount - (amount * rate)

    if amount <= 0:
        continue

    total = net
    count = count + 1

average = total / count
print(f"Total: {total}  Count: {count}  Average: {average:.2f}")
