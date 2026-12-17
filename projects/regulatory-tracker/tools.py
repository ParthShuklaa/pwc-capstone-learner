"""Regulatory Change Tracker · tools (Day 3 starter). Works as it is; make it yours in the lab (docs/DAY3_LAB.md, step 4).

Rules followed by every tool: Pydantic schema, a description that says WHEN to call it, errors as data,
no PII to the model, and an idempotent write. The risky tool is last and matches risky_action in project.yaml.
What to change today (marked CHANGE):
  1. Each docstring: say what the tool does and when to call it, in your domain's words.
  2. search_circulars/get_policy: point them at your real records (kb.jsonl is the starting data).
  3. map_impact: decide from data, not keywords (see projects/invoice-compliance/tools.py, compare_terms).
"""
from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

from app import toolkit
from app.project import load_project

PROJECT = load_project("regulatory-tracker")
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


@tool("search_circulars", args_schema=Query)
def search_circulars(query: str) -> str:
    """Search the regulatory change tracker knowledge base for the rules and records that answer the question. Call this first. Read-only."""  # CHANGE
    hits = toolkit.search_kb(PROJECT.kb, query)
    return toolkit.ok(results=[{"id": d["id"], "title": d["title"], "text": d["text"]} for d in hits])


@tool("get_policy", args_schema=RecordId)
def get_policy(record_id: str) -> str:
    """Fetch one record by id with all its details. Call this after search_circulars found the right id. Read-only."""  # CHANGE
    rec = KB.get(record_id)
    if not rec:
        return toolkit.error("NOT_FOUND", f"No record {record_id}. Known ids: {', '.join(list(KB)[:8])}")
    return toolkit.ok(record=toolkit.strip_pii(rec, PROJECT.pii_fields))


@tool("map_impact", args_schema=Query)
def map_impact(query: str) -> str:
    """Check the request against the rules and say whether create policy task is needed, with the evidence. Read-only."""  # CHANGE
    evidence = toolkit.search_kb(PROJECT.kb, query, top_k=2)
    needs = toolkit.wants_action(query, PROJECT.risky_action)     # CHANGE: decide from data, not keywords
    finding = (f"create policy task looks needed (evidence: {evidence[0]['title']})" if needs
               else f"no action needed (evidence: {evidence[0]['title']})")
    return toolkit.ok(needs_action=needs, finding=finding, evidence=[d["id"] for d in evidence])


@tool("create_policy_task", args_schema=ActionInput)
def create_policy_task(target: str, reason: str) -> str:
    """Create policy task for one record. This WRITES and needs manager approval. Call only after map_impact said it is needed."""  # CHANGE
    result = toolkit.record_action("create_policy_task", target, reason)
    return toolkit.ok(action_id=result["action_id"], duplicate=result["duplicate"])


TOOLS = [search_circulars, get_policy, map_impact, create_policy_task]   # the risky tool stays last
