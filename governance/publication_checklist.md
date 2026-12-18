# Publication Checklist — CARYE-AFJ-WCRETCEA v1.0 (Phase 5)

- [x] Zero real bank account numbers, payment credentials, or NIK/KTP patterns (`pytest` regex audit passed)
- [x] Zero live bank connections or payment processing (`bank_connection_flag = 0` on all 150 tech workflows)
- [x] Zero borrowing-volume success KPIs (`borrowing_volume_excluded = 1` on all 120 indicators)
- [x] All 28 tables present in SQLite, DuckDB, and CSV (6,222 total rows)
- [x] 13 verified Indonesian public legal seed instruments separated from 137 pending verification slots
- [x] 226 / 226 `pytest` QA checks passed (0 critical failures)
- [x] Offline static HTML portal staged at `docs/index.html` (zero external CDN/JS)
- [x] Private Kaggle metadata staged (`isPrivate: true`) at `data/synthetic/dataset-metadata.json`
- [ ] Human review before any external GitHub repository push, GitHub Pages activation, or Kaggle upload
