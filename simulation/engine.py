"""Deterministic, standard-library-only Veyra national simulation engine."""
from __future__ import annotations

import calendar
import hashlib
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from simulation.federal import regional_accounts

ROOT = Path(__file__).resolve().parents[1]
STATE_FILE = ROOT / "state" / "national.json"
REPORT_DIR = ROOT / "records" / "daily"


def load_state() -> dict:
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def validate(s: dict) -> None:
    """Reject malformed or internally inconsistent authoritative state."""
    if s.get("schema_version") != 1:
        raise ValueError("Unsupported state schema_version")
    if not isinstance(s.get("day"), int) or s["day"] < 0:
        raise ValueError("day must be a non-negative integer")
    try:
        date.fromisoformat(s["date"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("date must be an ISO-8601 calendar date") from exc

    p, e, f = s["population"], s["economy"], s["public_finance"]
    if not isinstance(p["total"], int) or p["total"] <= 0:
        raise ValueError("population.total must be a positive integer")
    for key in ("working_age_share", "labour_force_participation", "unemployment_rate"):
        if not math.isfinite(p[key]) or not 0 <= p[key] <= 1:
            raise ValueError(f"population.{key} must be between zero and one")
    if not math.isfinite(p["annual_natural_growth"]) or p["annual_natural_growth"] <= -1:
        raise ValueError("population.annual_natural_growth must be greater than -1")

    for key in ("annual_real_growth", "annual_inflation"):
        if not math.isfinite(e[key]) or e[key] <= -1:
            raise ValueError(f"economy.{key} must be finite and greater than -1")
    for key in ("base_interest_rate", "productivity_index", "confidence_index"):
        if not math.isfinite(e[key]) or e[key] < 0:
            raise ValueError(f"economy.{key} must be finite and non-negative")

    if not 0 <= s["government"]["approval_percent"] <= 100:
        raise ValueError("government.approval_percent must be between zero and 100")

    for key in ("treasury_cash_vcr", "annual_revenue_vcr", "annual_spending_vcr", "public_debt_vcr"):
        if not isinstance(f[key], int) or f[key] < 0:
            raise ValueError(f"public_finance.{key} must be a non-negative integer")
    for key in ("revenue_categories_vcr", "expenditure_categories_vcr"):
        categories = f[key]
        if not isinstance(categories, dict) or not categories:
            raise ValueError(f"public_finance.{key} must be a non-empty object")
        if any(not isinstance(value, int) or value < 0 for value in categories.values()):
            raise ValueError(f"public_finance.{key} values must be non-negative integers")
    if sum(f["revenue_categories_vcr"].values()) != f["annual_revenue_vcr"]:
        raise ValueError("Revenue categories do not reconcile to annual_revenue_vcr")
    if sum(f["expenditure_categories_vcr"].values()) != f["annual_spending_vcr"]:
        raise ValueError("Expenditure categories do not reconcile to annual_spending_vcr")

    sectors = e["sectors"]
    if not isinstance(sectors, dict) or len(sectors) < 2:
        raise ValueError("economy.sectors must contain at least two sectors")
    employment_share_total = 0.0
    for name, sector in sectors.items():
        if not isinstance(sector["nominal_value_added_vcr"], int) or sector["nominal_value_added_vcr"] <= 0:
            raise ValueError(f"economy.sectors.{name}.nominal_value_added_vcr must be a positive integer")
        if not math.isfinite(sector["annual_real_growth"]) or sector["annual_real_growth"] <= -1:
            raise ValueError(f"economy.sectors.{name}.annual_real_growth must be finite and greater than -1")
        if not math.isfinite(sector["employment_share"]) or not 0 <= sector["employment_share"] <= 1:
            raise ValueError(f"economy.sectors.{name}.employment_share must be between zero and one")
        employment_share_total += sector["employment_share"]
    if not math.isclose(employment_share_total, 1.0, abs_tol=1e-9):
        raise ValueError("Sector employment shares must sum to 1.0")
    if e["nominal_gdp_vcr"] <= 0 or sum(x["nominal_value_added_vcr"] for x in sectors.values()) != e["nominal_gdp_vcr"]:
        raise ValueError("Sector value added must reconcile exactly to nominal_gdp_vcr")


def digest(obj: dict) -> str:
    """Hash authoritative state while excluding the self-referential last_cycle record."""
    payload = dict(obj)
    payload.pop("last_cycle", None)
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def calendar_daily_amount(annual_amount: int, on_date: date) -> int:
    """Allocate an annual amount across a calendar year without rounding drift."""
    days = 366 if calendar.isleap(on_date.year) else 365
    day_number = on_date.timetuple().tm_yday
    return (annual_amount * day_number // days) - (annual_amount * (day_number - 1) // days)


def advance(s: dict) -> tuple[dict, dict]:
    """Advance exactly one simulated day using explicit, reproducible rules."""
    validate(s)
    before_hash = digest(s)
    n = json.loads(json.dumps(s))
    next_date = date.fromisoformat(n["date"]) + timedelta(days=1)
    n["day"] += 1
    n["date"] = next_date.isoformat()

    # Fiscal flows accrue against the actual 365/366-day calendar year.
    pf = n["public_finance"]
    opening_cash = pf["treasury_cash_vcr"]
    opening_debt = pf["public_debt_vcr"]
    daily_revenue_categories = {
        key: calendar_daily_amount(value, next_date)
        for key, value in pf["revenue_categories_vcr"].items()
    }
    daily_expenditure_categories = {
        key: calendar_daily_amount(value, next_date)
        for key, value in pf["expenditure_categories_vcr"].items()
    }
    daily_revenue = sum(daily_revenue_categories.values())
    daily_spending = sum(daily_expenditure_categories.values())
    net = daily_revenue - daily_spending

    # Deficits draw cash before borrowing; surpluses repay debt before cash accumulates.
    if net < 0:
        deficit = -net
        cash_draw = min(opening_cash, deficit)
        new_borrowing = deficit - cash_draw
        debt_repaid = 0
        closing_cash = opening_cash - cash_draw
        closing_debt = opening_debt + new_borrowing
    else:
        surplus = net
        debt_repaid = min(opening_debt, surplus)
        cash_draw = 0
        new_borrowing = 0
        closing_cash = opening_cash + (surplus - debt_repaid)
        closing_debt = opening_debt - debt_repaid

    pf["treasury_cash_vcr"] = closing_cash
    pf["public_debt_vcr"] = closing_debt

    # Sectoral value added drives GDP. Sector growth assumptions are real; a common
    # inflation assumption converts them to nominal values. Aggregate real growth is
    # the previous-period value-added-weighted mean of sector growth rates.
    days_in_year = 366 if calendar.isleap(next_date.year) else 365
    econ = n["economy"]
    previous_gdp = econ["nominal_gdp_vcr"]
    weighted_real_growth = 0.0
    sector_accounts = {}
    for name, sector in econ["sectors"].items():
        opening_value_added = sector["nominal_value_added_vcr"]
        weighted_real_growth += (opening_value_added / previous_gdp) * sector["annual_real_growth"]
        nominal_factor = (1 + sector["annual_real_growth"]) ** (1 / days_in_year) * (
            1 + econ["annual_inflation"]
        ) ** (1 / days_in_year)
        sector["nominal_value_added_vcr"] = round(opening_value_added * nominal_factor)
    econ["nominal_gdp_vcr"] = sum(
        sector["nominal_value_added_vcr"] for sector in econ["sectors"].values()
    )
    econ["annual_real_growth"] = weighted_real_growth

    # Population changes only through the declared natural-growth assumption.
    population = n["population"]
    annual_population_factor = 1 + population["annual_natural_growth"]
    population["total"] = round(population["total"] * annual_population_factor ** (1 / days_in_year))

    # Labour totals use published participation and unemployment assumptions.
    # Sector employment shares are distributions, not yet dynamic hiring/firing models.
    working_age_population = round(population["total"] * population["working_age_share"])
    labour_force = round(working_age_population * population["labour_force_participation"])
    unemployed = round(labour_force * population["unemployment_rate"])
    employed = labour_force - unemployed
    remaining_employment = employed
    sector_names = list(econ["sectors"])
    for name in sector_names[:-1]:
        sector = econ["sectors"][name]
        sector_employment = round(employed * sector["employment_share"])
        remaining_employment -= sector_employment
        sector_accounts[name] = {
            "nominal_value_added_vcr": sector["nominal_value_added_vcr"],
            "employment_share": sector["employment_share"],
            "employed_people": sector_employment,
        }
    last_name = sector_names[-1]
    last_sector = econ["sectors"][last_name]
    sector_accounts[last_name] = {
        "nominal_value_added_vcr": last_sector["nominal_value_added_vcr"],
        "employment_share": last_sector["employment_share"],
        "employed_people": remaining_employment,
    }

    # Approval, productivity and confidence remain unchanged until causal mechanisms exist.
    ledger = {
        "date": n["date"],
        "currency": "VCR",
        "opening_treasury_cash_vcr": opening_cash,
        "opening_public_debt_vcr": opening_debt,
        "revenue_categories_vcr": daily_revenue_categories,
        "expenditure_categories_vcr": daily_expenditure_categories,
        "total_revenue_vcr": daily_revenue,
        "total_expenditure_vcr": daily_spending,
        "net_budget_balance_vcr": net,
        "cash_draw_vcr": cash_draw,
        "new_borrowing_vcr": new_borrowing,
        "debt_repayment_vcr": debt_repaid,
        "closing_treasury_cash_vcr": closing_cash,
        "closing_public_debt_vcr": closing_debt,
    }
    if net != (closing_cash - opening_cash) - (closing_debt - opening_debt):
        raise RuntimeError("Daily Treasury ledger failed its financing identity")

    validate(n)
    federal_accounts = regional_accounts(n)
    after_hash = digest(n)
    n["last_cycle"] = {
        "day": n["day"],
        "date": n["date"],
        "previous_state_sha256": before_hash,
        "resulting_state_sha256": after_hash,
        "finance_ledger": ledger,
        "federal_accounts": federal_accounts,
    }
    report = {
        "country": "Republic of Veyra",
        "simulation_day": n["day"],
        "date": n["date"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "previous_state_sha256": before_hash,
        "resulting_state_sha256": after_hash,
        "finance_ledger": ledger,
        "population": population["total"],
        "labour_market": {
            "working_age_population": working_age_population,
            "labour_force": labour_force,
            "employed": employed,
            "unemployed": unemployed,
            "unemployment_rate_assumption": population["unemployment_rate"],
        },
        "sector_accounts": sector_accounts,
        "federal_accounts": federal_accounts,
        "nominal_gdp_vcr": econ["nominal_gdp_vcr"],
        "annual_real_growth_weighted": econ["annual_real_growth"],
        "annual_inflation_assumption": econ["annual_inflation"],
        "notes": [
            "All values are fictional model outputs.",
            "Fiscal flows reconcile exactly to annual category totals over a full calendar year.",
            "Deficits use Treasury cash before borrowing; surpluses repay debt before accumulating cash.",
            "Nominal GDP is the sum of sectoral value added; sector growth is real and inflation is applied separately.",
            "Labour-market counts use participation and unemployment assumptions; sector employment is distributed by fixed shares.",
            "Population changes only by the natural-growth assumption; migration is not modelled.",
            "Approval, productivity and confidence remain unchanged pending explicit causal submodels."
        ]
    }
    return n, report


def main() -> None:
    state = load_state()
    new_state, report = advance(state)
    STATE_FILE.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORT_DIR / f"day-{new_state['day']:06d}.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
