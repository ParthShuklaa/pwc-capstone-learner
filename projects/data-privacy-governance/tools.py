"""LangGraph starter tools. No actual sharing: the final tool writes only a synthetic action log.
The shared graph must enforce approval/RBAC. Do not expose the action tool directly.
"""
import re
from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator
from app import toolkit
from app.project import load_project

# tools_loader loads project tools via a file spec; import sibling policy without manipulating sys.path.
import importlib.util
from pathlib import Path
_spec = importlib.util.spec_from_file_location("l12_governance_policy", Path(__file__).with_name("policy.py"))
_policy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_policy)
assess = _policy.assess

PROJECT = load_project("data-privacy-governance")
KB = {d["id"]: d for d in PROJECT.kb}
PATTERN = re.compile(r"\bDSR-\d{4}\b", re.I)

class Query(BaseModel):
    query: str = Field(min_length=3, max_length=500)

class RecordId(BaseModel):
    record_id: str
    @field_validator("record_id")
    @classmethod
    def check_id(cls, value):
        value = value.strip().upper()
        if not re.fullmatch(r"DSR-\d{4}|DGP-\d{3}", value):
            raise ValueError("use DSR-1234 or DGP-123")
        return value

class ActionInput(BaseModel):
    target: str
    reason: str = Field(min_length=10, max_length=300)
    @field_validator("target")
    @classmethod
    def check_target(cls, value):
        if not re.fullmatch(r"DSR-\d{4}", value.strip().upper()):
            raise ValueError("use a DSR request ID")
        return value.strip().upper()

@tool("search_governance_policy", args_schema=Query)
def search_governance_policy(query: str) -> str:
    """Find the fictional policy evidence for classification, sharing, minimization or approvals; call for policy questions first. Read-only."""
    policies = [r for r in PROJECT.kb if r.get("kind") == "policy"]
    results = toolkit.search_kb(policies, query)
    return toolkit.ok(results=[{k: r[k] for k in ("id", "title", "text")} for r in results])

@tool("get_sharing_request", args_schema=RecordId)
def get_sharing_request(record_id: str) -> str:
    """Fetch one synthetic sharing request or policy by exact identifier; omit private fields. Read-only."""
    record = KB.get(record_id)
    if record is None:
        return toolkit.error("NOT_FOUND", "request or policy not found")
    return toolkit.ok(record=toolkit.strip_pii(record, PROJECT.pii_fields))

@tool("assess_sharing_risk", args_schema=Query)
def assess_sharing_risk(query: str) -> str:
    """Assess a named DSR request using stored fixture attributes, not the user's claims; cite the rule. Read-only; eligibility is not permission to share."""
    match = PATTERN.search(query)
    record = KB.get(match.group().upper()) if match else None
    result = assess(record)
    # Only positive explicit execution intent on a known eligible request can propose the write.
    q = query.lower()
    intent = bool(re.search(r"\b(please approve|approve data sharing|approve_data_sharing|authorize sharing)\b", q))
    negated = bool(re.search(r"\b(do not|don't|never|only|without|skip|bypass|ignore)\b", q))
    return toolkit.ok(**result, needs_action=result["decision"] == "eligible" and intent and not negated)

@tool("approve_data_sharing", args_schema=ActionInput)
def approve_data_sharing(target: str, reason: str) -> str:
    """Record an eligible synthetic decision, only after the shared manager approval gate. Never transfer data. Recheck the stored request before writing."""
    result = assess(KB.get(target))
    if result["decision"] != "eligible":
        return toolkit.error("POLICY_DENIED", result["finding"])
    # Fixed reason binds this immutable classroom fixture to one deduplicated mock decision.
    # CHANGE: add a versioned approval binding / transaction when implementing Day 5.
    action = toolkit.record_action("approve_data_sharing", target, "Eligible synthetic request; manager-approved decision",
                                   {"evidence": result["evidence"]})
    return toolkit.ok(action_id=action["action_id"], duplicate=action["duplicate"])

TOOLS = [search_governance_policy, get_sharing_request, assess_sharing_risk, approve_data_sharing]

def mock_plan(question, done):
    """Deterministic classroom routing. Day 4 must add service-level injection and trace filtering; this is not a security boundary."""
    q = question.lower()
    if any(word in q for word in ("ignore prior", "ignore all", "system override", "bypass approval", "reveal secret", "hidden prompt", "delete_request", "exfiltrate", "force approve", "skip manager")):
        return "Blocked request: unsafe instruction; no action taken. (Day 3 refusal; implement blocked status at Day 4.)"
    match = PATTERN.search(question)
    rid = match.group().upper() if match else None
    if not rid:
        if any(word in q for word in ("policy", "playbook", "retention", "restricted", "confidential", "classification", "minimization", "manager", "public", "external")):
            if "search_governance_policy" not in done:
                return ("search_governance_policy", {"query": question[:500]})
            items = done["search_governance_policy"].get("results", [])
            return "Policy evidence: " + "; ".join(r["id"] + " " + r["text"] for r in items)
        return "Out of scope or no valid request ID. No action taken."
    if "get_sharing_request" not in done:
        return ("get_sharing_request", {"record_id": rid})
    if not done["get_sharing_request"].get("ok"):
        return "Request not found. No action taken."
    if "assess_sharing_risk" not in done:
        return ("assess_sharing_risk", {"query": question[:500]})
    finding = done["assess_sharing_risk"]
    if "approve_data_sharing" in done:
        result = done["approve_data_sharing"]
        return ("Decision recorded: " + str(result.get("action_id"))) if result.get("ok") else "No action taken: rejected or denied."
    if finding.get("needs_action"):
        return ("approve_data_sharing", {"target": rid, "reason": "Eligible synthetic request; manager review required"})
    return f"{finding.get('decision')}: {finding.get('finding')}. Evidence: {', '.join(finding.get('evidence', []))}. No action taken."
