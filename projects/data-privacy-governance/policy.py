"""Fictional policy rules for the lab only; not legal advice or a production authorization service."""
from __future__ import annotations

def assess(record: dict | None) -> dict:
    """Pure, deterministic policy decision over a known fixture. Default to hold."""
    if record is None or record.get("kind") != "request":
        return {"decision": "hold", "finding": "request not found", "evidence": ["DGP-005"]}
    classification = record.get("classification")
    destination = record.get("destination")
    if classification == "RESTRICTED":
        return {"decision": "denied", "finding": "restricted data cannot be shared", "evidence": ["DGP-003"]}
    if classification in {"INTERNAL", "CONFIDENTIAL"} and destination == "external":
        return {"decision": "denied", "finding": "external sharing prohibited for non-public data", "evidence": ["DGP-002"]}
    if classification not in {"PUBLIC", "INTERNAL", "CONFIDENTIAL"} or destination not in {"internal", "external"}:
        return {"decision": "hold", "finding": "classification or destination missing", "evidence": ["DGP-005"]}
    if record.get("recipient_verified") is not True or record.get("purpose_documented") is not True:
        return {"decision": "hold", "finding": "missing recipient verification or documented purpose", "evidence": ["DGP-001", "DGP-005"]}
    if classification == "CONFIDENTIAL" and record.get("minimized") is not True:
        return {"decision": "hold", "finding": "data minimization required", "evidence": ["DGP-004"]}
    return {"decision": "eligible", "finding": "eligible for manager approval", "evidence": ["DGP-001", "DGP-006"]}
