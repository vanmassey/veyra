"""Derived regional accounts for Veyra's provisional federal design."""
from __future__ import annotations
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEDERATION_FILE = ROOT / "config" / "federation.json"


def load_federation() -> dict:
    return json.loads(FEDERATION_FILE.read_text(encoding="utf-8"))


def allocate(total: int, shares: list[float]) -> list[int]:
    """Allocate an integer total, assigning rounding residual to the final unit."""
    if not shares:
        raise ValueError("Cannot allocate across an empty list")
    amounts = [round(total * share) for share in shares[:-1]]
    amounts.append(total - sum(amounts))
    if any(value < 0 for value in amounts):
        raise ValueError("Allocation produced a negative amount")
    return amounts


def validate_federation(config: dict, sector_names: set[str]) -> None:
    if config.get("schema_version") != 1:
        raise ValueError("Unsupported federation schema_version")
    units = config.get("federal_units")
    if not isinstance(units, list) or len(units) < 2:
        raise ValueError("A federation requires at least two federal units")
    ids = [unit.get("id") for unit in units]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("Federal unit IDs must be present and unique")
    if not math.isclose(sum(unit["population_share"] for unit in units), 1.0, abs_tol=1e-9):
        raise ValueError("Federal unit population shares must sum to 1.0")
    for unit in units:
        for key in ("sector_output_shares", "sector_employment_shares"):
            shares = unit[key]
            if set(shares) != sector_names:
                raise ValueError(f"{unit['id']}.{key} must cover exactly the national sectors")
            if any(not math.isfinite(value) or not 0 <= value <= 1 for value in shares.values()):
                raise ValueError(f"{unit['id']}.{key} values must be between zero and one")
    for sector in sector_names:
        for key in ("sector_output_shares", "sector_employment_shares"):
            total = sum(unit[key][sector] for unit in units)
            if not math.isclose(total, 1.0, abs_tol=1e-9):
                raise ValueError(f"Federal {key} for {sector} must sum to 1.0")


def regional_accounts(state: dict, config: dict | None = None) -> dict:
    """Derive regional population, employment and value-added accounts from national totals."""
    config = config or load_federation()
    sectors = state["economy"]["sectors"]
    validate_federation(config, set(sectors))
    units = config["federal_units"]
    population = state["population"]
    populations = allocate(population["total"], [u["population_share"] for u in units])
    working_age = round(population["total"] * population["working_age_share"])
    labour_force = round(working_age * population["labour_force_participation"])
    unemployed = round(labour_force * population["unemployment_rate"])
    employed = labour_force - unemployed
    sector_names = list(sectors)
    sector_employment_totals = allocate(employed, [sectors[name]["employment_share"] for name in sector_names])
    rows = [{
        "id": unit["id"], "name": unit["name"],
        "administrative_status": unit["administrative_status"],
        "population": regional_population, "nominal_gdp_vcr": 0,
        "employed_people": 0, "sector_accounts": {},
    } for unit,regional_population in zip(units,populations)]
    for sector_name,national_employment in zip(sector_names,sector_employment_totals):
        sector=sectors[sector_name]
        output_values=allocate(sector["nominal_value_added_vcr"],[u["sector_output_shares"][sector_name] for u in units])
        employment_values=allocate(national_employment,[u["sector_employment_shares"][sector_name] for u in units])
        for row,output,workers in zip(rows,output_values,employment_values):
            row["nominal_gdp_vcr"]+=output
            row["employed_people"]+=workers
            row["sector_accounts"][sector_name]={"nominal_value_added_vcr":output,"employed_people":workers}
    for row in rows:
        row["nominal_gdp_per_capita_vcr"]=round(row["nominal_gdp_vcr"]/row["population"])
    totals={
        "population":sum(row["population"] for row in rows),
        "nominal_gdp_vcr":sum(row["nominal_gdp_vcr"] for row in rows),
        "employed_people":sum(row["employed_people"] for row in rows),
        "working_age_population":working_age,
        "labour_force":labour_force,
        "unemployed_people":unemployed,
    }
    if totals["population"] != population["total"]:
        raise RuntimeError("Regional population does not reconcile to national population")
    if totals["nominal_gdp_vcr"] != state["economy"]["nominal_gdp_vcr"]:
        raise RuntimeError("Regional GDP does not reconcile to national GDP")
    if totals["employed_people"] != employed:
        raise RuntimeError("Regional employment does not reconcile to national employment")
    return {"federal_units":rows,"national_totals":totals}
