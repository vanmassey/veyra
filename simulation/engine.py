"""Deterministic, standard-library-only Veyra national simulation engine."""
from __future__ import annotations

import hashlib
import json
import math
from datetime import date, timedelta, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_FILE = ROOT / "state" / "national.json"
REPORT_DIR = ROOT / "records" / "daily"


def load_state() -> dict:
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def validate(s: dict) -> None:
    assert s["schema_version"] == 1
    assert isinstance(s["day"], int) and s["day"] >= 0
    p, e, f = s["population"], s["economy"], s["public_finance"]
    assert p["total"] > 0
    for key in ("working_age_share", "labour_force_participation", "unemployment_rate"):
        assert 0 <= p[key] <= 1, key
    for key in ("annual_real_growth", "annual_inflation", "base_interest_rate"):
        assert math.isfinite(e[key]), key
    assert 0 <= s["government"]["approval_percent"] <= 100
    assert f["treasury_cash_vcr"] >= 0
    assert f["public_debt_vcr"] >= 0
    assert e["nominal_gdp_vcr"] > 0


def digest(obj: dict) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def advance(s: dict) -> tuple[dict, dict]:
    """Advance exactly one simulated day using explicit, reproducible rules."""
    validate(s)
    before_hash = digest(s)
    n = json.loads(json.dumps(s))
    next_date = date.fromisoformat(n["date"]) + timedelta(days=1)
    n["day"] += 1
    n["date"] = next_date.isoformat()

    # Daily accruals are derived from annual nominal flows using a 365-day convention.
    pf = n["public_finance"]
    daily_revenue = round(pf["annual_revenue_vcr"] / 365)
    daily_spending = round(pf["annual_spending_vcr"] / 365)
    net = daily_revenue - daily_spending
    pf["treasury_cash_vcr"] += net
    if net < 0:
        pf["public_debt_vcr"] += -net
    else:
        pf["public_debt_vcr"] = max(0, pf["public_debt_vcr"] - net)

    # Small daily drift toward annual macroeconomic assumptions.
    econ = n["economy"]
    daily_growth = econ["annual_real_growth"] / 365
    daily_inflation = econ["annual_inflation"] / 365
    econ["nominal_gdp_vcr"] = round(
        econ["nominal_gdp_vcr"] * (1 + daily_growth + daily_inflation)
    )
    econ["productivity_index"] = round(econ["productivity_index"] * (1 + daily_growth / 4), 6)

    # Population changes at a conservative annualised natural-growth assumption.
    n["population"]["total"] = round(n["population"]["total"] * (1 + 0.006 / 365))

    # Deterministic confidence response to fiscal daily balance; bounded by constitutional limits.
    fiscal_signal = max(-0.02, min(0.02, net / max(1, pf["annual_revenue_vcr"])))
    n["government"]["approval_percent"] = round(
        max(0, min(100, n["government"]["approval_percent"] + fiscal_signal * 0.1)), 3
    )

    validate(n)
    after_hash = digest(n)
    report = {
        "country": "Republic of Veyra",
        "simulation_day": n["day"],
        "date": n["date"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "previous_state_sha256": before_hash,
        "resulting_state_sha256": after_hash,
        "daily_revenue_vcr": daily_revenue,
        "daily_spending_vcr": daily_spending,
        "daily_balance_vcr": net,
        "treasury_cash_vcr": pf["treasury_cash_vcr"],
        "public_debt_vcr": pf["public_debt_vcr"],
        "population": n["population"]["total"],
        "nominal_gdp_vcr": econ["nominal_gdp_vcr"],
        "annual_real_growth_assumption": econ["annual_real_growth"],
        "annual_inflation_assumption": econ["annual_inflation"],
        "notes": [
            "All values are fictional model outputs.",
            "Annual flows are accrued using a 365-day convention.",
            "This first model is deliberately simple and will be expanded only with documented assumptions."
        ]
    }
    n["last_cycle"] = {
        "day": n["day"],
        "date": n["date"],
        "previous_state_sha256": before_hash,
        "resulting_state_sha256": after_hash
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
