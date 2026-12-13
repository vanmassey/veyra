import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from simulation.engine import advance, calendar_daily_amount, digest, load_state, validate


class NationalEngineTests(unittest.TestCase):
    def test_initial_state_is_valid(self):
        validate(load_state())

    def test_one_cycle_advances_exactly_one_day(self):
        old = load_state()
        new, report = advance(old)
        self.assertEqual(new["day"], old["day"] + 1)
        self.assertEqual(report["simulation_day"], new["day"])
        self.assertEqual(new["date"], "2026-12-14")

    def test_cycle_is_deterministic_except_timestamp(self):
        old = load_state()
        a, ra = advance(old)
        b, rb = advance(old)
        self.assertEqual(a, b)
        ra.pop("generated_at_utc")
        rb.pop("generated_at_utc")
        self.assertEqual(ra, rb)

    def test_negative_treasury_is_rejected(self):
        bad = load_state()
        bad["public_finance"]["treasury_cash_vcr"] = -1
        with self.assertRaises(ValueError):
            validate(bad)

    def test_sector_value_added_reconciles_to_gdp(self):
        state = load_state()
        sectors = state["economy"]["sectors"]
        self.assertEqual(sum(x["nominal_value_added_vcr"] for x in sectors.values()),
                         state["economy"]["nominal_gdp_vcr"])
        self.assertAlmostEqual(sum(x["employment_share"] for x in sectors.values()), 1.0)

    def test_sector_growth_drives_gdp_and_employment_totals(self):
        new, report = advance(load_state())
        sectors = new["economy"]["sectors"]
        self.assertEqual(sum(x["nominal_value_added_vcr"] for x in sectors.values()),
                         new["economy"]["nominal_gdp_vcr"])
        self.assertEqual(sum(x["employed_people"] for x in report["sector_accounts"].values()),
                         report["labour_market"]["employed"])
        self.assertAlmostEqual(report["annual_real_growth_weighted"], 0.018, places=6)

    def test_invalid_sector_output_is_rejected(self):
        bad = load_state()
        bad["economy"]["sectors"]["industry"]["nominal_value_added_vcr"] += 1
        with self.assertRaises(ValueError):
            validate(bad)

    def test_budget_categories_reconcile(self):
        state = load_state()
        finance = state["public_finance"]
        self.assertEqual(sum(finance["revenue_categories_vcr"].values()), finance["annual_revenue_vcr"])
        self.assertEqual(sum(finance["expenditure_categories_vcr"].values()), finance["annual_spending_vcr"])

    def test_mismatched_budget_categories_are_rejected(self):
        bad = load_state()
        bad["public_finance"]["revenue_categories_vcr"]["personal_income_tax"] += 1
        with self.assertRaises(ValueError):
            validate(bad)

    def test_annual_accrual_reconciles_without_rounding_drift(self):
        state = load_state()
        for year, days in ((2027, 365), (2028, 366)):
            for categories_key in ("revenue_categories_vcr", "expenditure_categories_vcr"):
                for category, annual_amount in state["public_finance"][categories_key].items():
                    accrued = sum(
                        calendar_daily_amount(annual_amount, date(year, 1, 1) + timedelta(days=i))
                        for i in range(days)
                    )
                    self.assertEqual(accrued, annual_amount, f"{year}: {category}")

    def test_deficit_uses_cash_before_borrowing(self):
        old = load_state()
        new, report = advance(old)
        ledger = report["finance_ledger"]
        self.assertLess(ledger["net_budget_balance_vcr"], 0)
        self.assertGreater(ledger["cash_draw_vcr"], 0)
        self.assertEqual(ledger["new_borrowing_vcr"], 0)
        self.assertEqual(new["public_finance"]["public_debt_vcr"], old["public_finance"]["public_debt_vcr"])
        self.assertEqual(ledger["net_budget_balance_vcr"],
                         (ledger["closing_treasury_cash_vcr"] - ledger["opening_treasury_cash_vcr"]) -
                         (ledger["closing_public_debt_vcr"] - ledger["opening_public_debt_vcr"]))

    def test_deficit_borrows_after_cash_is_exhausted(self):
        old = load_state()
        old["public_finance"]["treasury_cash_vcr"] = 0
        new, report = advance(old)
        ledger = report["finance_ledger"]
        self.assertEqual(ledger["cash_draw_vcr"], 0)
        self.assertEqual(ledger["new_borrowing_vcr"], -ledger["net_budget_balance_vcr"])
        self.assertEqual(new["public_finance"]["treasury_cash_vcr"], 0)
        self.assertGreater(new["public_finance"]["public_debt_vcr"], old["public_finance"]["public_debt_vcr"])

    def test_surplus_reduces_debt_before_cash_accumulates(self):
        old = load_state()
        old["public_finance"]["annual_revenue_vcr"] += 2_000_000_000
        old["public_finance"]["revenue_categories_vcr"]["other_revenue"] += 2_000_000_000
        new, report = advance(old)
        ledger = report["finance_ledger"]
        self.assertGreater(ledger["net_budget_balance_vcr"], 0)
        self.assertGreater(ledger["debt_repayment_vcr"], 0)
        self.assertEqual(ledger["closing_treasury_cash_vcr"], ledger["opening_treasury_cash_vcr"])
        self.assertLess(new["public_finance"]["public_debt_vcr"], old["public_finance"]["public_debt_vcr"])

    def test_state_digest_matches_report_hash(self):
        new, report = advance(load_state())
        self.assertEqual(digest(new), report["resulting_state_sha256"])


# Governance procedures are tested separately from the national economic cycle.
from simulation.governance import (
    load_bill_register,
    load_institutions,
    transition_bill,
    validate_bill,
    validate_bill_register,
    validate_institutions,
)


class GovernanceProcedureTests(unittest.TestCase):
    def test_provisional_institutional_design_is_valid(self):
        institutions = load_institutions()
        validate_institutions(institutions)
        self.assertEqual(len(institutions["executive"]["cabinet"]["ministries"]), 8)
        self.assertEqual(institutions["legislature"]["members"], [])

    def test_bill_register_starts_empty_and_pre_operational(self):
        register = load_bill_register()
        self.assertEqual(register["register_status"], "pre_operational")
        self.assertEqual(register["bills"], [])
        self.assertEqual(register["bill_count"], 0)
        validate_bill_register(register)

    def test_bill_cannot_skip_legislative_stages(self):
        draft = {
            "bill_id": "VY-BILL-2026-001",
            "title": "Public Accounts Transparency Bill",
            "created_on": "2026-12-13",
            "status": "draft",
        }
        with self.assertRaises(ValueError):
            transition_bill(draft, "passed", {})

    def test_bill_requires_text_sponsor_and_fiscal_assessment(self):
        draft = {
            "bill_id": "VY-BILL-2026-002",
            "title": "Public Data Standards Bill",
            "created_on": "2026-12-13",
            "status": "draft",
        }
        with self.assertRaises(ValueError):
            transition_bill(draft, "introduced", {"sponsor": "Cabinet"})

    def test_bill_needs_committee_report_quorum_vote_and_assent(self):
        bill = {
            "bill_id": "VY-BILL-2026-003",
            "title": "Public Accounts Transparency Bill",
            "created_on": "2026-12-13",
            "status": "draft",
        }
        bill = transition_bill(bill, "introduced", {
            "sponsor": "Prime Minister",
            "bill_text": "A complete illustrative draft bill.",
            "fiscal_assessment": {"status": "costed", "estimated_vcr": 1000000},
            "introduced_on": "2026-12-13",
        })
        bill = transition_bill(bill, "committee_review", {
            "assigned_committee": "Finance and Appropriations",
            "referred_on": "2026-12-13",
        })
        bill = transition_bill(bill, "reported", {
            "committee_report": "Published committee report: recommend passage.",
            "reported_on": "2026-12-13",
        })
        with self.assertRaises(ValueError):
            transition_bill(bill, "passed", {
                "recorded_vote": {
                    "date": "2026-12-13", "votes_for": 30, "votes_against": 10,
                    "abstentions": 0, "members_present": 40,
                }
            })
        bill = transition_bill(bill, "passed", {
            "recorded_vote": {
                "date": "2026-12-13", "votes_for": 70, "votes_against": 40,
                "abstentions": 5, "members_present": 115,
            }
        })
        with self.assertRaises(ValueError):
            transition_bill(bill, "assented", {})
        bill = transition_bill(bill, "assented", {
            "presidential_assent": {"signed_by": "President of the Republic", "date": "2026-12-14"}
        })
        bill = transition_bill(bill, "in_force", {"commencement_date": "2027-01-01"})
        self.assertEqual(bill["status"], "in_force")
        validate_bill(bill)

    def test_bill_vote_must_match_recorded_outcome(self):
        reported = {
            "bill_id": "VY-BILL-2026-004",
            "title": "Illustrative Bill",
            "created_on": "2026-12-13",
            "status": "reported",
            "sponsor": "Cabinet",
            "bill_text": "Illustrative full text.",
            "fiscal_assessment": {"status": "completed", "estimated_vcr": 0},
            "introduced_on": "2026-12-13",
            "assigned_committee": "Finance and Appropriations",
            "referred_on": "2026-12-13",
            "committee_report": "No recommendation.",
            "reported_on": "2026-12-13",
        }
        with self.assertRaises(ValueError):
            transition_bill(reported, "rejected", {
                "recorded_vote": {
                    "date": "2026-12-13", "votes_for": 80, "votes_against": 20,
                    "abstentions": 0, "members_present": 100,
                }
            })



from simulation.federal import load_federation, regional_accounts, validate_federation


class FederalAccountsTests(unittest.TestCase):
    def test_federal_configuration_is_valid(self):
        federation = load_federation()
        state = load_state()
        validate_federation(federation, set(state["economy"]["sectors"]))
        self.assertEqual(len(federation["federal_units"]), 6)

    def test_regional_accounts_reconcile_to_national_totals(self):
        state = load_state()
        report = regional_accounts(state)
        rows = report["federal_units"]
        totals = report["national_totals"]
        self.assertEqual(sum(x["population"] for x in rows), state["population"]["total"])
        self.assertEqual(sum(x["nominal_gdp_vcr"] for x in rows), state["economy"]["nominal_gdp_vcr"])
        self.assertEqual(sum(x["employed_people"] for x in rows), totals["employed_people"])
        for sector in state["economy"]["sectors"]:
            self.assertEqual(
                sum(x["sector_accounts"][sector]["nominal_value_added_vcr"] for x in rows),
                state["economy"]["sectors"][sector]["nominal_value_added_vcr"],
            )

    def test_daily_report_contains_federal_accounts(self):
        new, report = advance(load_state())
        self.assertEqual(len(report["federal_accounts"]["federal_units"]), 6)
        self.assertEqual(report["federal_accounts"]["national_totals"]["population"], report["population"])
        self.assertEqual(new["last_cycle"]["federal_accounts"], report["federal_accounts"])

    def test_invalid_regional_distribution_is_rejected(self):
        federation = load_federation()
        federation["federal_units"][0]["sector_output_shares"]["agriculture"] += 0.1
        with self.assertRaises(ValueError):
            validate_federation(federation, set(load_state()["economy"]["sectors"]))

if __name__ == "__main__":
    unittest.main()
