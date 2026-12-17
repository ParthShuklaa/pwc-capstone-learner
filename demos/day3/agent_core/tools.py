"""Day 3 · Tools done right (Demo 6).

Four domain tools for the reference project (Invoice Compliance Agent).
Each tool has:
  * a Pydantic input schema  (Pydantic in Python is like zod in your Express API)
  * a clear description      (the model reads it to decide when to call the tool)
  * validation               (bad input returns an error the model can read, never a crash)
  * idempotency on the write (the same request twice creates ONE ticket, not two)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "invoice_compliance.json"
DATA = json.loads(DATA_FILE.read_text())
CONTRACTS = {c["contract_id"]: c for c in DATA["contracts"]}
INVOICES = {i["invoice_id"]: i for i in DATA["invoices"]}

# Tickets live here in mock mode. In your capstone this is a real system (Jira, ServiceNow, a Mongo collection).
TICKETS: dict[str, dict] = {}

# Tools that change something outside the agent. These must wait for a Manager.
RISKY_TOOLS = {"create_exception_ticket"}  # CHANGE: name your project's risky action here


def _error(code: str, message: str) -> str:
    """Tools return errors as data. The model reads them and can retry or explain."""
    return json.dumps({"ok": False, "error": code, "message": message})


# ---------- 1. get_invoice (read-only) ----------
class GetInvoiceInput(BaseModel):
    invoice_id: str = Field(description="Invoice id such as INV-1043")

    @field_validator("invoice_id")
    @classmethod
    def must_look_like_invoice(cls, v: str) -> str:
        v = v.strip().upper()
        if not v.startswith("INV-"):
            raise ValueError("invoice_id must start with INV-")
        return v


@tool("get_invoice", args_schema=GetInvoiceInput)
def get_invoice(invoice_id: str) -> str:
    """Fetch one invoice by id: vendor, units, rate, payment days and late fee. Read-only."""
    inv = INVOICES.get(invoice_id.strip().upper())
    if not inv:
        return _error("NOT_FOUND", f"No invoice {invoice_id}. Known ids: {', '.join(INVOICES)}")
    safe = {k: v for k, v in inv.items() if k != "bank_account"}  # never hand PII to the model
    return json.dumps({"ok": True, "invoice": safe})


# ---------- 2. search_contracts (read-only) ----------
class SearchContractsInput(BaseModel):
    vendor: str = Field(min_length=2, description="Vendor name or part of it, e.g. 'Fabrikam'")


@tool("search_contracts", args_schema=SearchContractsInput)
def search_contracts(vendor: str) -> str:
    """Find active contracts for a vendor. Use this before compare_terms. Read-only."""
    hits = [c for c in CONTRACTS.values() if vendor.lower() in c["vendor"].lower()]
    if not hits:
        return _error("NO_CONTRACT", f"No contract found for vendor '{vendor}'")
    return json.dumps({"ok": True, "contracts": hits})


# ---------- 3. compare_terms (read-only, deterministic) ----------
class CompareTermsInput(BaseModel):
    invoice_id: str = Field(description="Invoice id such as INV-1043")
    contract_id: str = Field(description="Contract id such as C-203")


@tool("compare_terms", args_schema=CompareTermsInput)
def compare_terms(invoice_id: str, contract_id: str) -> str:
    """Compare an invoice with its contract. Returns every mismatch with expected and actual values."""
    inv = INVOICES.get(invoice_id.strip().upper())
    con = CONTRACTS.get(contract_id.strip().upper())
    if not inv or not con:
        return _error("BAD_IDS", "Unknown invoice_id or contract_id")
    if inv["vendor"] != con["vendor"]:
        return _error("VENDOR_MISMATCH", f"{invoice_id} is from {inv['vendor']}, {contract_id} is for {con['vendor']}")
    issues = []
    if inv["rate_per_unit"] > con["rate_per_unit"]:
        issues.append({"field": "rate_per_unit", "expected": con["rate_per_unit"], "actual": inv["rate_per_unit"]})
    if inv["units"] > con["max_monthly_units"]:
        issues.append({"field": "units", "expected": f"<= {con['max_monthly_units']}", "actual": inv["units"]})
    if inv["payment_days"] < con["payment_days"]:
        issues.append({"field": "payment_days", "expected": con["payment_days"], "actual": inv["payment_days"]})
    if inv["late_fee"] > 0 and not con["late_fee_allowed"]:
        issues.append({"field": "late_fee", "expected": 0, "actual": inv["late_fee"]})
    overcharge = max(0.0, (inv["rate_per_unit"] - con["rate_per_unit"]) * inv["units"]) + (
        inv["late_fee"] if not con["late_fee_allowed"] else 0.0)
    return json.dumps({"ok": True, "compliant": not issues, "issues": issues,
                       "estimated_overcharge_inr": round(overcharge, 2)})


# ---------- 4. create_exception_ticket (WRITE, risky, idempotent) ----------
class CreateTicketInput(BaseModel):
    invoice_id: str = Field(description="Invoice that breaks its contract")
    reason: str = Field(min_length=10, max_length=300, description="One-line reason for the exception")
    severity: str = Field(default="medium", description="low, medium or high")

    @field_validator("severity")
    @classmethod
    def allowed_severity(cls, v: str) -> str:
        v = v.lower()
        if v not in {"low", "medium", "high"}:
            raise ValueError("severity must be low, medium or high")
        return v


@tool("create_exception_ticket", args_schema=CreateTicketInput)
def create_exception_ticket(invoice_id: str, reason: str, severity: str = "medium") -> str:
    """Raise an exception ticket for a non-compliant invoice. This WRITES to the ticket system
    and needs Manager approval. Call it only after compare_terms found issues."""
    key = hashlib.sha256(f"{invoice_id.upper()}|{reason.strip().lower()}".encode()).hexdigest()[:10]
    if key in TICKETS:  # idempotency: same request, same ticket
        return json.dumps({"ok": True, "ticket_id": TICKETS[key]["ticket_id"], "duplicate": True})
    ticket_id = f"EXC-{len(TICKETS) + 1:04d}"
    TICKETS[key] = {"ticket_id": ticket_id, "invoice_id": invoice_id.upper(), "reason": reason, "severity": severity}
    return json.dumps({"ok": True, "ticket_id": ticket_id, "duplicate": False})


SAFE_TOOLS = [get_invoice, search_contracts, compare_terms]
ALL_TOOLS = SAFE_TOOLS + [create_exception_ticket]
TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}
