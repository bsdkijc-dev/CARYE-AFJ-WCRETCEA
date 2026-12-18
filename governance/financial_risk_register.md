# Financial Risk & Prohibition Register

1. Unauthorised deposit-taking, lending, or payment processing — **PROHIBITED** (`UU 4/2023`, `POJK 47/2024`, `PBI 23/6/PBI/2021`).
2. Predatory trade credit or hidden fees — flagged via `predatory_flag` when effective APR > 36% or upfront fee > 3.5%.
3. Personal financial data exposure — blocked via regex privacy suite (`UU 27/2022`).
4. Borrowing volume mistaken for success KPI — blocked via `borrowing_volume_excluded = 1`.
