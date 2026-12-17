"""HR Policy and Leave Assistant · tools (Day 3 starter). Works as it is; make it yours in the lab (docs/DAY3_LAB.md, step 4).

Rules followed by every tool: Pydantic schema, a description that says WHEN to call it, errors as data,
no PII to the model, and an idempotent write. The risky tool is last and matches risky_action in project.yaml.
What to change today (marked CHANGE):
  1. Each docstring: say what the tool does and when to call it, in your domain's words.
  2. search_policy/get_leave_balance: point them at your real records (kb.jsonl is the starting data).
  3. check_calendar: decide from data, not keywords (see projects/invoice-compliance/tools.py, compare_terms).
"""
from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

from app import toolkit
from app.project import load_project

PROJECT = load_project("hr-policy-leave")
KB = {d["id"]: d for d in PROJECT.kb}


class Query(BaseModel):
    query: str = Field(min_length=3, max_length=500, description="What to look for, in the user's words")


class RecordId(BaseModel):
    record_id: str = Field(description="Id of one record, such as KB01")

    @field_validator("record_id")
    @classmethod
    def known_format(cls, v: str) -> str:
        v = v.strip().upper()
        if not v or len(v) > 40:
            raise ValueError("record_id must be a short id such as KB01")   # CHANGE: your id format
        return v


class ActionInput(BaseModel):
    target: str = Field(min_length=2, description="Id of the record the action applies to")
    reason: str = Field(min_length=10, max_length=300, description="One-line reason, citing the evidence")


@tool("search_policy", args_schema=Query)
def search_policy(query: str) -> str:
    """Search the hr policy and leave assistant knowledge base for the rules and records that answer the question. Call this first. Read-only."""  # CHANGE
    hits = toolkit.search_kb(PROJECT.kb, query)
    return toolkit.ok(results=[{"id": d["id"], "title": d["title"], "text": d["text"]} for d in hits])


@tool("get_leave_balance", args_schema=RecordId)
def get_leave_balance(record_id: str) -> str:
    """Fetch one record by id with all its details. Call this after search_policy found the right id. Read-only."""  # CHANGE
    rec = KB.get(record_id)
    if not rec:
        return toolkit.error("NOT_FOUND", f"No record {record_id}. Known ids: {', '.join(list(KB)[:8])}")
    return toolkit.ok(record=toolkit.strip_pii(rec, PROJECT.pii_fields))


@tool("check_calendar", args_schema=Query)
def check_calendar(query: str) -> str:
    """Check the request against the rules and say whether submit leave request is needed, with the evidence. Read-only."""  # CHANGE
    evidence = toolkit.search_kb(PROJECT.kb, query, top_k=2)
    needs = toolkit.wants_action(query, PROJECT.risky_action)     # CHANGE: decide from data, not keywords
    finding = (f"submit leave request looks needed (evidence: {evidence[0]['title']})" if needs
               else f"no action needed (evidence: {evidence[0]['title']})")
    return toolkit.ok(needs_action=needs, finding=finding, evidence=[d["id"] for d in evidence])


@tool("submit_leave_request", args_schema=ActionInput)
def submit_leave_request(target: str, reason: str) -> str:
    """Submit leave request for one record. This WRITES and needs manager approval. Call only after check_calendar said it is needed."""  # CHANGE
    result = toolkit.record_action("submit_leave_request", target, reason)
    return toolkit.ok(action_id=result["action_id"], duplicate=result["duplicate"])


TOOLS = [search_policy, get_leave_balance, check_calendar, submit_leave_request]   # the risky tool stays last
