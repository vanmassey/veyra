"""Evidence-gated institutional and legislative procedures for Veyra."""
from __future__ import annotations

import copy
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTITUTIONS_FILE = ROOT / "config" / "institutions.json"
BILLS_FILE = ROOT / "government" / "legislature" / "bills.json"

ALLOWED_TRANSITIONS = {
    "draft": {"introduced", "withdrawn"},
    "introduced": {"committee_review", "withdrawn"},
    "committee_review": {"reported", "withdrawn"},
    "reported": {"passed", "rejected", "withdrawn"},
    "passed": {"assented"},
    "assented": {"in_force"},
    "in_force": set(),
    "rejected": set(),
    "withdrawn": set(),
}


def load_institutions() -> dict:
    return json.loads(INSTITUTIONS_FILE.read_text(encoding="utf-8"))


def load_bill_register() -> dict:
    return json.loads(BILLS_FILE.read_text(encoding="utf-8"))


def _valid_date(value: object, field: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO date")
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO date") from exc


def validate_institutions(config: dict) -> None:
    if config.get("schema_version") != 1:
        raise ValueError("Unsupported institutions schema_version")
    ministries = config["executive"]["cabinet"]["ministries"]
    ids = [m["id"] for m in ministries]
    if not ministries or len(ids) != len(set(ids)):
        raise ValueError("Cabinet ministries must have unique IDs")
    for ministry in ministries:
        if not ministry.get("title") or not ministry.get("portfolio") or not ministry.get("responsibilities"):
            raise ValueError(f"Ministry {ministry['id']} is missing its mandate")
    legislature = config["legislature"]
    seats = legislature["design_target_seats"]
    quorum = legislature["quorum_fraction"]
    if not isinstance(seats, int) or seats <= 0:
        raise ValueError("Legislature design_target_seats must be a positive integer")
    if not 0 < quorum <= 1:
        raise ValueError("Legislature quorum_fraction must be in (0, 1]")
    members = legislature.get("members", [])
    if legislature.get("status") != "constituted" and members:
        raise ValueError("A legislature that is not constituted cannot have members")
    member_ids = [member.get("member_id") for member in members]
    if len(member_ids) != len(set(member_ids)):
        raise ValueError("Legislative member IDs must be unique")
    court_ids = [court["id"] for court in config["judiciary"]["institutions"]]
    if len(court_ids) != len(set(court_ids)):
        raise ValueError("Judicial institution IDs must be unique")
    for office in config["independent_offices"]:
        if not office.get("independence_required"):
            raise ValueError(f"Independent office {office['id']} must have an independence safeguard")


def validate_bill(bill: dict, seat_count: int = 120) -> None:
    if not bill.get("bill_id") or not bill.get("title"):
        raise ValueError("Every bill requires bill_id and title")
    if not re.fullmatch(r"VY-BILL-\d{4}-\d{3,}", bill["bill_id"]):
        raise ValueError("bill_id must use VY-BILL-YYYY-NNN format")
    status = bill.get("status")
    if status not in ALLOWED_TRANSITIONS:
        raise ValueError(f"Unknown bill status: {status}")
    _valid_date(bill.get("created_on"), "created_on")

    if status in {"introduced", "committee_review", "reported", "passed", "rejected", "assented", "in_force"}:
        if not bill.get("sponsor") or not bill.get("bill_text"):
            raise ValueError("An introduced bill requires a sponsor and full bill_text")
        fiscal = bill.get("fiscal_assessment")
        if not isinstance(fiscal, dict) or not fiscal.get("status") or "estimated_vcr" not in fiscal:
            raise ValueError("An introduced bill requires a documented fiscal_assessment")
        if not isinstance(fiscal["estimated_vcr"], int) or fiscal["estimated_vcr"] < 0:
            raise ValueError("fiscal_assessment.estimated_vcr must be a non-negative integer")
        _valid_date(bill.get("introduced_on"), "introduced_on")

    if status in {"committee_review", "reported", "passed", "rejected", "assented", "in_force"}:
        if not bill.get("assigned_committee"):
            raise ValueError("Bill must be assigned to a committee before review")
        _valid_date(bill.get("referred_on"), "referred_on")
    if status in {"reported", "passed", "rejected", "assented", "in_force"}:
        if not bill.get("committee_report"):
            raise ValueError("A bill requires a published committee report before a floor vote")
        _valid_date(bill.get("reported_on"), "reported_on")

    if status in {"passed", "rejected", "assented", "in_force"}:
        vote = bill.get("recorded_vote")
        if not isinstance(vote, dict):
            raise ValueError("A bill requires a recorded vote")
        fields = ("votes_for", "votes_against", "abstentions", "members_present")
        if any(not isinstance(vote.get(k), int) or vote[k] < 0 for k in fields):
            raise ValueError("Recorded vote counts must be non-negative integers")
        total = vote["votes_for"] + vote["votes_against"] + vote["abstentions"]
        if total != vote["members_present"] or total > seat_count:
            raise ValueError("Recorded vote totals must equal members present and cannot exceed seats")
        quorum = seat_count // 2 + 1
        if vote["members_present"] < quorum:
            raise ValueError("The recorded vote did not reach the parliamentary quorum")
        _valid_date(vote.get("date"), "recorded_vote.date")
        if status in {"passed", "assented", "in_force"} and vote["votes_for"] <= vote["votes_against"]:
            raise ValueError("A passed bill requires more votes for than against")
        if status == "rejected" and vote["votes_for"] > vote["votes_against"]:
            raise ValueError("A rejected bill cannot have more votes for than against")

    if status in {"assented", "in_force"}:
        assent = bill.get("presidential_assent")
        if not isinstance(assent, dict) or not assent.get("signed_by"):
            raise ValueError("A passed bill requires recorded presidential assent")
        _valid_date(assent.get("date"), "presidential_assent.date")
        if date.fromisoformat(assent["date"]) < date.fromisoformat(bill["recorded_vote"]["date"]):
            raise ValueError("Presidential assent cannot predate the parliamentary vote")
    if status == "in_force":
        _valid_date(bill.get("commencement_date"), "commencement_date")
        if date.fromisoformat(bill["commencement_date"]) < date.fromisoformat(bill["presidential_assent"]["date"]):
            raise ValueError("A bill cannot commence before presidential assent")


def validate_bill_register(register: dict, seat_count: int = 120) -> None:
    if register.get("schema_version") != 1:
        raise ValueError("Unsupported bill-register schema_version")
    bills = register.get("bills")
    if not isinstance(bills, list):
        raise ValueError("Bill register bills must be a list")
    if register.get("bill_count") != len(bills):
        raise ValueError("Bill register count does not match its records")
    identifiers = [bill.get("bill_id") for bill in bills]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Bill register contains duplicate bill IDs")
    for bill in bills:
        validate_bill(bill, seat_count=seat_count)
    expected_status = "pre_operational" if not bills else "active"
    if register.get("register_status") != expected_status:
        raise ValueError(f"Bill register status must be {expected_status}")


def transition_bill(bill: dict, target_status: str, evidence: dict, seat_count: int = 120) -> dict:
    """Return a validated copy after an allowed, evidence-backed bill transition."""
    current = bill.get("status")
    if target_status not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValueError(f"Illegal bill transition: {current} -> {target_status}")
    if not isinstance(evidence, dict):
        raise ValueError("Transition evidence must be an object")
    candidate = copy.deepcopy(bill)
    candidate.update(copy.deepcopy(evidence))
    candidate["status"] = target_status
    validate_bill(candidate, seat_count=seat_count)
    return candidate
