"""220+ QA Test Suite for CARYE-AFJ-WCRETCEA v1.1.0 (Micro-Agent 60).

Covers all 14 Section 10 quality-assurance categories against the local
SQLite & DuckDB Phase 3 synthetic pilot databases.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import duckdb
import pytest

BASE = Path(__file__).resolve().parents[1]
SQLITE_PATH = BASE / "data/synthetic/carye_60_pilot.sqlite"
DUCKDB_PATH = BASE / "data/synthetic/carye_60_pilot.duckdb"

TARGETS = {
    "rural_communities": 12,
    "aggregate_producer_segments": 600,
    "aggregate_cooperative_profiles": 60,
    "aggregate_youth_segments": 600,
    "agricultural_transaction_scenarios": 300,
    "working_capital_constraint_scenarios": 250,
    "receivables_records": 400,
    "invoice_verification_scenarios": 200,
    "ethical_trade_credit_scenarios": 200,
    "cooperative_cashflow_scenarios": 200,
    "financial_administration_employment_profiles": 300,
    "administrative_service_enterprise_scenarios": 150,
    "internal_control_scenarios": 150,
    "supplier_credit_scenarios": 200,
    "buyer_payment_risk_scenarios": 200,
    "seasonal_cashflow_simulations": 250,
    "financial_partner_categories": 80,
    "debt_distress_scenarios": 200,
    "financial_inclusion_scenarios": 200,
    "financial_technology_workflows": 150,
    "risk_protection_scenarios": 150,
    "financial_literacy_scenarios": 150,
    "financial_dispute_scenarios": 150,
    "regulatory_instruments": 150,
    "regulatory_provisions": 300,
    "evidence_records": 300,
    "policy_interventions": 200,
    "evaluation_indicators": 120,
}

FINANCIAL_SCENARIO_TABLES = [
    "agricultural_transaction_scenarios",
    "working_capital_constraint_scenarios",
    "receivables_records",
    "ethical_trade_credit_scenarios",
    "cooperative_cashflow_scenarios",
    "supplier_credit_scenarios",
    "seasonal_cashflow_simulations",
]

VALID_STAGES = {
    "1_draft", "2_issued", "3_delivered", "4_accepted", "5_due",
    "6_partially_paid", "7_paid", "8_disputed", "9_overdue",
    "10_closed_writeoff_authorised",
}

VALID_SHOCKS = {
    "1_normal_payment_cycle", "2_delayed_payment", "3_partial_payment",
    "4_order_cancellation", "5_lower_commodity_prices", "6_higher_input_costs",
    "7_harvest_disruption", "8_combined_liquidity_shock",
}

COMMON_META_COLS = [
    "record_id", "module_id", "dataset_classification", "evidence_status",
    "source_reference", "created_at", "updated_at", "validation_status",
    "regulatory_refs", "related_ids", "is_synthetic",
    "synthetic_generation_method", "synthetic_assumption_notes",
]

VERIFIED_REG_IDS = [
    "REG-COOP-01", "REG-FIN-01", "REG-OJK-01", "REG-COOP-02", "REG-COOP-03",
    "REG-MFI-01", "REG-MFI-02", "REG-LPB-01", "REG-CON-02", "REG-PAY-01",
    "REG-PDP-01", "REG-CON-01", "REG-LAB-01", "REG-ITE-01", "REG-MFI-03",
]


@pytest.fixture(scope="session")
def sconn():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


@pytest.fixture(scope="session")
def dconn():
    conn = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    yield conn
    conn.close()


# --- Category 1 & 2: Table Presence, Exact Row Counts (28 + 28 = 56 tests) ---
@pytest.mark.parametrize("table,expected", list(TARGETS.items()))
def test_sqlite_table_exact_count(sconn, table, expected):
    actual = sconn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    assert actual == expected, f"{table}: expected {expected}, got {actual}"


@pytest.mark.parametrize("table,expected", list(TARGETS.items()))
def test_duckdb_table_exact_count(dconn, table, expected):
    actual = dconn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    assert actual == expected, f"DuckDB {table}: expected {expected}, got {actual}"


# --- Category 3: Common Metadata Columns on all 28 tables (28 tests) ---
@pytest.mark.parametrize("table", list(TARGETS.keys()))
def test_common_metadata_columns_present(sconn, table):
    cols = {r[1] for r in sconn.execute(f"PRAGMA table_info({table})").fetchall()}
    missing = [c for c in COMMON_META_COLS if c not in cols]
    assert not missing, f"{table} missing metadata cols: {missing}"


# --- Category 4: Synthetic Separation Flag on non-regulatory tables (27 tests) ---
@pytest.mark.parametrize("table", [t for t in TARGETS if t != "regulatory_instruments"])
def test_is_synthetic_enforced(sconn, table):
    non_syn = sconn.execute(f"SELECT COUNT(*) FROM {table} WHERE is_synthetic != 1").fetchone()[0]
    assert non_syn == 0, f"{table} has {non_syn} non-synthetic rows"


# --- Category 5: Verified Regulatory Seed Validity (15 tests + 5 = 20 tests) ---
@pytest.mark.parametrize("reg_id", VERIFIED_REG_IDS)
def test_verified_regulatory_instrument_present(sconn, reg_id):
    row = sconn.execute(
        "SELECT verification_status, official_source_url, effective_date, is_synthetic FROM regulatory_instruments WHERE instrument_id = ?",
        (reg_id,),
    ).fetchone()
    assert row is not None, f"Missing {reg_id}"
    assert row["verification_status"] == "verified_public"
    assert row["official_source_url"].startswith("https://")
    assert len(row["effective_date"]) == 10
    assert row["is_synthetic"] == 0


def test_regulatory_pending_slots_flagged_synthetic(sconn):
    cnt = sconn.execute(
        "SELECT COUNT(*) FROM regulatory_instruments WHERE verification_status='pending_verification' AND is_synthetic=1"
    ).fetchone()[0]
    assert cnt == 135


def test_pp49_2025_effective_date(sconn):
    eff = sconn.execute("SELECT effective_date FROM regulatory_instruments WHERE instrument_id='REG-LAB-01'").fetchone()[0]
    assert eff == "2025-12-17"


def test_pojk22_2023_collection_hours_noted(sconn):
    txt = sconn.execute("SELECT relevant_provisions_summary FROM regulatory_instruments WHERE instrument_id='REG-CON-02'").fetchone()[0]
    assert "08:00-20:00" in txt


def test_pbi23_6_2021_effective_date(sconn):
    eff = sconn.execute("SELECT effective_date FROM regulatory_instruments WHERE instrument_id='REG-PAY-01'").fetchone()[0]
    assert eff == "2021-07-01"


def test_uu27_2022_pdp_effective_date(sconn):
    eff = sconn.execute("SELECT effective_date FROM regulatory_instruments WHERE instrument_id='REG-PDP-01'").fetchone()[0]
    assert eff == "2022-10-17"


# --- Category 6: Financial Scenario Schema & Hypothetical Flag (7 * 3 = 21 tests) ---
@pytest.mark.parametrize("table", FINANCIAL_SCENARIO_TABLES)
def test_financial_scenario_currency_idr(sconn, table):
    bad = sconn.execute(f"SELECT COUNT(*) FROM {table} WHERE currency != 'IDR'").fetchone()[0]
    assert bad == 0


@pytest.mark.parametrize("table", FINANCIAL_SCENARIO_TABLES)
def test_financial_scenario_hypothetical_flag(sconn, table):
    bad = sconn.execute(f"SELECT COUNT(*) FROM {table} WHERE is_hypothetical_amount != 1").fetchone()[0]
    assert bad == 0


@pytest.mark.parametrize("table", FINANCIAL_SCENARIO_TABLES)
def test_financial_scenario_positive_principal(sconn, table):
    bad = sconn.execute(f"SELECT COUNT(*) FROM {table} WHERE principal_amount <= 0").fetchone()[0]
    assert bad == 0


# --- Category 7: Receivables 10-Stage Lifecycle & Integrity (10 + 4 = 14 tests) ---
@pytest.mark.parametrize("stage", sorted(VALID_STAGES))
def test_receivable_stage_populated(sconn, stage):
    cnt = sconn.execute("SELECT COUNT(*) FROM receivables_records WHERE stage_1_to_10=?", (stage,)).fetchone()[0]
    assert cnt > 0, f"Stage {stage} missing"


def test_receivable_no_invalid_stages(sconn):
    rows = [r[0] for r in sconn.execute("SELECT DISTINCT stage_1_to_10 FROM receivables_records").fetchall()]
    assert set(rows).issubset(VALID_STAGES)


def test_receivable_paid_equals_principal(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM receivables_records WHERE stage_1_to_10='7_paid' AND amount_paid_idr != principal_amount"
    ).fetchone()[0]
    assert bad == 0


def test_receivable_draft_not_enforceable(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM receivables_records WHERE stage_1_to_10='1_draft' AND enforceable_verified_flag != 0"
    ).fetchone()[0]
    assert bad == 0


def test_receivable_partial_paid_strictly_between(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM receivables_records WHERE stage_1_to_10='6_partially_paid' AND (amount_paid_idr <= 0 OR amount_paid_idr >= principal_amount)"
    ).fetchone()[0]
    assert bad == 0


# --- Category 8: Seasonal Shock Scenarios (8 + 2 = 10 tests) ---
@pytest.mark.parametrize("shock", sorted(VALID_SHOCKS))
def test_seasonal_shock_scenario_present(sconn, shock):
    cnt = sconn.execute("SELECT COUNT(*) FROM seasonal_cashflow_simulations WHERE shock_type=?", (shock,)).fetchone()[0]
    assert cnt > 0


def test_normal_cycle_zero_delta(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM seasonal_cashflow_simulations WHERE shock_type='1_normal_payment_cycle' AND cashflow_delta_pct != 0.0"
    ).fetchone()[0]
    assert bad == 0


def test_simulation_labeled_not_a_prediction(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM seasonal_cashflow_simulations WHERE fee_assumptions NOT LIKE '%NOT_A_PREDICTION%'"
    ).fetchone()[0]
    assert bad == 0


# --- Category 9: Prohibited Financial Activity & No Bank Connection (8 tests) ---
def test_no_bank_connections_in_fintech_workflows(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM financial_technology_workflows WHERE bank_connection_flag != 0").fetchone()[0]
    assert bad == 0


def test_all_fintech_workflows_local_first(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM financial_technology_workflows WHERE local_first_flag != 1").fetchone()[0]
    assert bad == 0


def test_all_service_enterprises_non_lending(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM administrative_service_enterprise_scenarios WHERE non_lending_verified != 1").fetchone()[0]
    assert bad == 0


def test_all_dispute_docs_non_adjudicative(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM financial_dispute_scenarios WHERE non_adjudicative_flag != 1").fetchone()[0]
    assert bad == 0


def test_all_literacy_non_promotional(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM financial_literacy_scenarios WHERE non_promotional_flag != 1").fetchone()[0]
    assert bad == 0


def test_all_partner_categories_licensed_or_admin(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM financial_partner_categories WHERE unlicensed_flag != 0").fetchone()[0]
    assert bad == 0


def test_all_youth_roles_advice_prohibited_ack(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM financial_administration_employment_profiles WHERE advice_prohibited_ack != 1").fetchone()[0]
    assert bad == 0


def test_no_borrowing_volume_as_kpi(sconn):
    bad = sconn.execute("SELECT COUNT(*) FROM evaluation_indicators WHERE borrowing_volume_excluded != 1").fetchone()[0]
    assert bad == 0


# --- Category 10: Trade Credit Cost, Predatory & Affordability Checks (6 tests) ---
def test_trade_credit_effective_apr_exceeds_or_equals_nominal(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM ethical_trade_credit_scenarios WHERE apr_effective_pct + 0.01 < interest_assumption_pct"
    ).fetchone()[0]
    assert bad == 0


def test_predatory_flag_set_when_apr_over_36(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM ethical_trade_credit_scenarios WHERE apr_effective_pct > 36.0 AND predatory_flag != 1"
    ).fetchone()[0]
    assert bad == 0


def test_supplier_unregistered_input_fails_affordability(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM supplier_credit_scenarios WHERE registered_input_flag = 0 AND affordability_pass != 0"
    ).fetchone()[0]
    assert bad == 0


def test_working_capital_structural_loss_not_borrow_justified(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM working_capital_constraint_scenarios WHERE constraint_class='structural_unit_economics_loss' AND borrowing_justified_flag != 0"
    ).fetchone()[0]
    assert bad == 0


def test_debt_distress_non_debt_exit_present(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM debt_distress_scenarios WHERE non_debt_exit_path IS NULL OR non_debt_exit_path=''"
    ).fetchone()[0]
    assert bad == 0


def test_cashflow_net_gap_math_exact(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM cooperative_cashflow_scenarios WHERE net_gap_idr != (principal_amount - outflows_idr)"
    ).fetchone()[0]
    assert bad == 0


# --- Category 11: Privacy Regex Audit across all 28 tables (28 tests) ---
NIK_REGEX = re.compile(r"\b\d{16}\b")
BANK_REGEX = re.compile(r"\b(?:008|009|014|002|451)\d{9,13}\b")


@pytest.mark.parametrize("table", list(TARGETS.keys()))
def test_no_nik_or_bank_account_patterns(sconn, table):
    rows = sconn.execute(f"SELECT * FROM {table} LIMIT 200").fetchall()
    for row in rows:
        blob = " ".join(str(v) for v in row if v is not None)
        assert not NIK_REGEX.search(blob), f"Potential 16-digit NIK in {table}"
        assert not BANK_REGEX.search(blob), f"Potential bank account number in {table}"


# --- Category 12: Employment, Inclusion, Buyer Risk, Internal Controls & Governance (10 tests) ---
def test_all_youth_roles_paid(sconn):
    assert sconn.execute("SELECT COUNT(*) FROM financial_administration_employment_profiles WHERE paid_role_flag != 1 OR monthly_pay_idr < 2000000").fetchone()[0] == 0


def test_youth_hours_within_cap(sconn):
    assert sconn.execute("SELECT COUNT(*) FROM financial_administration_employment_profiles WHERE hours_per_week > 40").fetchone()[0] == 0


def test_inclusion_offline_and_no_profiling(sconn):
    assert sconn.execute("SELECT COUNT(*) FROM financial_inclusion_scenarios WHERE offline_pathway_flag != 1 OR no_sensitive_profiling_flag != 1").fetchone()[0] == 0


def test_buyer_risk_defamation_safe(sconn):
    assert sconn.execute("SELECT COUNT(*) FROM buyer_payment_risk_scenarios WHERE defamation_safe_flag != 1").fetchone()[0] == 0


def test_internal_controls_audit_trail_logic(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM internal_control_scenarios WHERE (segregation_of_duties_ok=0 OR dual_approval_ok=0) AND audit_trail_intact=1"
    ).fetchone()[0]
    assert bad == 0


def test_invoice_triple_match_logic(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM invoice_verification_scenarios WHERE (po_present=0 OR delivery_receipt_present=0 OR acceptance_signed=0) AND triple_match_pass=1"
    ).fetchone()[0]
    assert bad == 0


def test_policy_ten_point_test_pass(sconn):
    assert sconn.execute("SELECT COUNT(*) FROM policy_interventions WHERE ten_point_test_pass != 1").fetchone()[0] == 0


def test_evidence_provenance_hashes_valid(sconn):
    rows = sconn.execute("SELECT provenance_hash FROM evidence_records").fetchall()
    assert all(len(r[0]) == 16 and re.fullmatch(r"[0-9a-f]{16}", r[0]) for r in rows)


def test_dispute_wage_handoff_to_agent15_46(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM financial_dispute_scenarios WHERE dispute_type='unpaid_worker_wage' AND agent15_46_handoff != 1"
    ).fetchone()[0]
    assert bad == 0


def test_governance_files_exist():
    for rel in ["README.md", "governance/approval_register.md", "governance/financial_risk_register.md", "governance/change_log.md", "data/schemas/carye_60_schema.sql"]:
        assert (BASE / rel).exists(), f"Missing {rel}"


# --- Category 13: Corrections of version 1.1.0 ---
@pytest.mark.parametrize("reg_id,effective_date,legal_status", [
    ("REG-MFI-01", "2015-01-08", "in_force"),
    ("REG-COOP-02", "2023-06-20", "in_force"),
    ("REG-COOP-03", "2020-10-15", "in_force"),
    ("REG-FIN-01", "2023-01-12", "in_force_amended_2026"),
    ("REG-MFI-02", "2015-01-08", "revoked"),
    ("REG-MFI-03", "2024-12-27", "in_force"),
    ("REG-ITE-01", "2008-04-21", "in_force_amended_2024"),
])
def test_legal_facts_corrected(sconn, reg_id, effective_date, legal_status):
    row = sconn.execute("SELECT effective_date, legal_status FROM regulatory_instruments WHERE instrument_id=?", (reg_id,)).fetchone()
    assert tuple(row) == (effective_date, legal_status)


@pytest.mark.parametrize("table", list(TARGETS.keys()))
def test_cited_regulations_exist(sconn, table):
    known = {r[0] for r in sconn.execute("SELECT instrument_id FROM regulatory_instruments")}
    for (refs,) in sconn.execute(f"SELECT regulatory_refs FROM {table}"):
        assert set(json.loads(refs)) <= known


@pytest.mark.parametrize("table", [t for t in FINANCIAL_SCENARIO_TABLES if t != "receivables_records"])
def test_due_date_is_payment_date_plus_duration(sconn, table):
    bad = sconn.execute(
        f"SELECT COUNT(*) FROM {table} WHERE julianday(due_date) - julianday(payment_date) != scenario_duration_days"
    ).fetchone()[0]
    assert bad == 0


def test_receivables_add_up_to_transaction(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM (SELECT r.tx_id, SUM(r.principal_amount) s, MAX(t.principal_amount) p FROM receivables_records r "
        "JOIN agricultural_transaction_scenarios t ON t.record_id = r.tx_id GROUP BY r.tx_id) WHERE s != p"
    ).fetchone()[0]
    assert bad == 0


def test_failed_invoice_not_enforceable(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM invoice_verification_scenarios v JOIN receivables_records r ON r.record_id = v.receivable_id "
        "WHERE v.triple_match_pass = 0 AND r.enforceable_verified_flag = 1"
    ).fetchone()[0]
    assert bad == 0


def test_credit_partner_may_lend(sconn):
    bad = sconn.execute(
        "SELECT COUNT(*) FROM ethical_trade_credit_scenarios e JOIN financial_partner_categories p ON p.record_id = e.partner_cat_id "
        "WHERE p.category_type = 'coop_service_provider_non_lending'"
    ).fetchone()[0]
    assert bad == 0
