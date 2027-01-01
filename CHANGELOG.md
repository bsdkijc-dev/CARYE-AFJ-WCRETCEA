# CARYE-60 Ag Finance Justice Synthetic Pilot: changes

## 1.1.0 (1 January 2027)

3,387 cells in 2,782 rows of 16 tables changed. Rows, columns and row order are the same. The other 12 CSV files are unchanged. updated_at is new in every changed row and is not counted.

| Rule | Cells | Rows |
|---|---|---|
| legal facts corrected | 20 | 7 |
| two empty slots filled with real regulations | 66 | 10 |
| provision topic = topic of the linked instrument | 299 | 299 |
| law label only on statutory mappings of real laws | 153 | 153 |
| cash-flow date inside its month | 182 | 182 |
| due date = payment date + duration | 1,396 | 1,396 |
| receivables add up to the transaction | 480 | 400 |
| buyer term = term of the transaction | 159 | 159 |
| no payment history for unverified buyers | 18 | 18 |
| discrepancy names the missing document | 70 | 70 |
| not enforceable if the invoice check fails | 40 | 40 |
| dispute linked to a receivable in a fitting stage | 298 | 149 |
| unpaid wages flag follows the warning list | 94 | 94 |
| handoff exactly for insurance referrals | 44 | 44 |
| offline way for mainly offline villages | 2 | 2 |
| registered seeds are registered | 2 | 1 |
| credit partner is a category that may lend | 64 | 32 |

Two record IDs changed: REG-PEND-014 is now REG-ITE-01 (UU 11/2008), REG-PEND-015 is now REG-MFI-03 (POJK 41/2024). The table now holds 15 real regulations and 135 empty slots.

The DuckDB file now also opens with DuckDB 1.x.

All rows except the 15 regulations are still synthetic.

## 1.0 (18 December 2026)

First version.
