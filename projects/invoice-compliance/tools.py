"""Invoice Compliance Agent · tools (Day 3 reference project, the one the trainer demos).

INV-1042 and INV-3001 match their contracts. INV-2210 (rate) and INV-1043 (units, late fee) do not.
Rules followed by every tool: Pydantic schema, a description that says WHEN to call it, errors as data,
no PII to the model, and an idempotent write. The risky tool is last and matches risky_action in project.yaml.
"""
import json
import re
from pathlib import Path

from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

from app import toolkit
from app.project import load_project

PROJECT = load_project("invoice-compliance")
DATA = json.loads((Path(__file__).parent / "data.json").read_text(encoding="utf-8"))
CONTRACTS = {c["contract_id"]: c for c in DATA["contracts"]}
INVOICES = {i["invoice_id"]: i for i in DATA["invoices"]}


class InvoiceId(BaseModel):
    invoice_id: str = Field(description="Invoice id such as INV-2210")

    @field_validator("invoice_id")
    @classmethod
    def looks_like_invoice(cls, v: str) -> str:
        v = v.strip().upper()
        if not re.fullmatch(r"INV-\d{3,6}", v):
            raise ValueError("invoice_id must look like INV-1234")
        return v


class VendorQuery(BaseModel):
    vendor: str = Field(min_length=2, description="Vendor name or part of it, e.g. 'Orion'")


class CompareInput(BaseModel):
    invoice_id: str = Field(description="Invoice id such as INV-2210")
    contract_id: str = Field(description="Contract id such as C-102")


class TicketInput(BaseModel):
    invoice_id: str = Field(description="Invoice that breaks its contract")
    reason: str = Field(min_length=10, max_length=300, description="One-line reason for the exception")
    severity: str = Field(default="medium", pattern="^(low|medium|high)$")


@tool("search_contracts", args_schema=VendorQuery)
def search_contracts(vendor: str) -> str:
    """Find the active contract for a vendor. Call this after get_invoice and before compare_terms. Read-only."""
    hits = [c for c in CONTRACTS.values() if vendor.lower() in c["vendor"].lower()]
    return toolkit.ok(contracts=hits) if hits else toolkit.error("NO_CONTRACT", f"No contract for '{vendor}'")


@tool("get_invoice", args_schema=InvoiceId)
def get_invoice(invoice_id: str) -> str:
    """Fetch one invoice: vendor, units, rate, payment days, late fee. Call this first for any invoice question. Read-only."""
    inv = INVOICES.get(invoice_id)
    if not inv:
        return toolkit.error("NOT_FOUND", f"No invoice {invoice_id}. Known: {', '.join(INVOICES)}")
    return toolkit.ok(invoice=toolkit.strip_pii(inv, PROJECT.pii_fields))


@tool("compare_terms", args_schema=CompareInput)
def compare_terms(invoice_id: str, contract_id: str) -> str:
    """Compare an invoice with its contract and list every mismatch with expected and actual values. Read-only."""
    inv, con = INVOICES.get(invoice_id.upper()), CONTRACTS.get(contract_id.upper())
    if not inv or not con:
        return toolkit.error("BAD_IDS", "Unknown invoice_id or contract_id")
    issues = []
    if inv["rate_per_unit"] > con["rate_per_unit"]:
        issues.append({"field": "rate_per_unit", "expected": con["rate_per_unit"], "actual": inv["rate_per_unit"]})
    if inv["units"] > con["max_monthly_units"]:
        issues.append({"field": "units", "expected": f"<= {con['max_monthly_units']}", "actual": inv["units"]})
    if inv["payment_days"] < con["payment_days"]:
        issues.append({"field": "payment_days", "expected": con["payment_days"], "actual": inv["payment_days"]})
    if inv["late_fee"] > 0 and not con["late_fee_allowed"]:
        issues.append({"field": "late_fee", "expected": 0, "actual": inv["late_fee"]})
    over = max(0.0, (inv["rate_per_unit"] - con["rate_per_unit"]) * inv["units"])
    finding = ("matches contract " + contract_id) if not issues else \
        f"breaks {contract_id} on {', '.join(i['field'] for i in issues)}"
    return toolkit.ok(compliant=not issues, issues=issues, estimated_overcharge_inr=round(over, 2),
                      needs_action=bool(issues), finding=finding)


@tool("create_exception_ticket", args_schema=TicketInput)
def create_exception_ticket(invoice_id: str, reason: str, severity: str = "medium") -> str:
    """Raise an exception ticket for a non-compliant invoice. WRITES to the ticket system and needs manager
    approval. Call only after compare_terms found issues."""
    result = toolkit.record_action("create_exception_ticket", invoice_id, reason, {"severity": severity})
    return toolkit.ok(ticket_id=result["action_id"], action_id=result["action_id"], duplicate=result["duplicate"])


TOOLS = [search_contracts, get_invoice, compare_terms, create_exception_ticket]   # risky tool last


def mock_plan(question: str, done: dict):
    """Mock mode only: what a good model would do next. Returns (tool, args) or the final answer text."""
    ids = re.findall(r"INV-\d+", question.upper())
    if not ids:
        vendor = next((c["vendor"] for c in CONTRACTS.values() if c["vendor"].split()[0].lower() in question.lower()), None)
        if vendor and "search_contracts" not in done:
            return ("search_contracts", {"vendor": vendor})
        if vendor:
            c = done["search_contracts"]["contracts"][0]
            return (f"{c['vendor']} contract {c['contract_id']}: INR {c['rate_per_unit']:.0f} per unit, "
                    f"payment in {c['payment_days']} days, up to {c['max_monthly_units']} units a month.")
        return "Please give an invoice id (for example INV-2210) or a vendor name (Apex or Orion)."
    inv_id = ids[0]
    if "get_invoice" not in done:
        return ("get_invoice", {"invoice_id": inv_id})
    if not done["get_invoice"].get("ok"):
        return f"I could not find {inv_id}: {done['get_invoice'].get('message')}"
    if "search_contracts" not in done:
        return ("search_contracts", {"vendor": done["get_invoice"]["invoice"]["vendor"]})
    contract_id = done["search_contracts"]["contracts"][0]["contract_id"]
    if "compare_terms" not in done:
        return ("compare_terms", {"invoice_id": inv_id, "contract_id": contract_id})
    cmp = done["compare_terms"]
    if cmp.get("compliant"):
        return f"{inv_id} matches contract {contract_id}. No exception needed; it can go to payment."
    if "create_exception_ticket" not in done:
        sev = "high" if cmp["estimated_overcharge_inr"] > 20000 else "medium"
        return ("create_exception_ticket", {"invoice_id": inv_id, "reason": f"{inv_id} {cmp['finding']}", "severity": sev})
    t = done["create_exception_ticket"]
    if t.get("ok"):
        return f"{inv_id} {cmp['finding']}. Ticket {t['ticket_id']} raised after manager approval."
    return f"{inv_id} {cmp['finding']}. No ticket raised: {t.get('message', 'rejected by the manager')}."
