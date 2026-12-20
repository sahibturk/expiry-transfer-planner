# Should we move this stock?

A Delhi order needs 80 cups of yogurt. Delhi has 10. Noida has 135, but owes its own customers 40. Which lots can leave today?

Download and unzip the repository, then open [the sample report](example/index.html) locally. [Preview the CSV](example/review.csv) directly on GitHub.

Run the synthetic example with Python 3.10+ from the repo root. No packages or network access required.

    python planner.py lots.csv orders.csv --today 2026-07-01
    python -m unittest

Open **out/index.html** to filter the pick list. Send **out/review.csv** to the warehouse for review. Each run replaces these files.

| Decision | Units | Reason |
|---|---:|---|
| Move L01 and L02 | 50 + 20 | Earlier expiry first, after home reservations |
| Leave milk order A4 short | 30 | Arrives on expiry day, below the one-day buffer |
| Leave curd order A5 short | 15 | Freight exceeds unit cost |

The 70 cups represent ₹1,610 at cost less freight. This is a scenario estimate. The stock could still sell locally. No actual savings are claimed.

## Bring a client export

Use the two CSV headers as the contract. Supply unique lot and order IDs, consistent site and SKU codes, integer units, ISO dates and unit cost in paise. Include only available inventory and confirmed outstanding demand. Use one unit of measure per SKU. Overdue orders need manual review.

Set --transit 2 to simulate slower delivery. Both transfers disappear. Set --buffer for required days of life on the due date and --freight for paise per unit. Transit and buffer use calendar days. Dispatch is today.

This greedy rule protects home demand even when an earlier external order loses out. It assumes unlimited vehicle capacity and identical lanes. Check cartons, cold storage and route availability before dispatch. Runtime scales with orders × lots. For larger exports partition by SKU.
