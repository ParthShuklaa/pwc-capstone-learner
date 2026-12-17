"""The model behind the agent.

MODE=mock (default): a deterministic planner that behaves like a tool-calling model.
                     No keys, same result for every learner, so the lesson is the graph, not the model.
MODE=live:           Azure OpenAI (GPT-4o or GPT-4o-mini) through langchain-openai, with the same tools.
"""
from __future__ import annotations

import json
import os
import re
import uuid

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

SYSTEM_PROMPT = (
    "You are an invoice compliance analyst for the finance team. "
    "Always check facts with tools: get_invoice, then search_contracts, then compare_terms. "
    "If compare_terms finds issues, call create_exception_ticket once with a short reason. "
    "Never invent numbers. Finish with a 2-line summary for the analyst."
)


def _tool_results(messages) -> dict[str, dict]:
    """Latest result of each tool, parsed from ToolMessages."""
    out: dict[str, dict] = {}
    for m in messages:
        if isinstance(m, ToolMessage):
            try:
                out[m.name] = json.loads(m.content)
            except (json.JSONDecodeError, TypeError):
                out[m.name] = {"ok": False, "raw": str(m.content)}
    return out


def _call(name: str, args: dict) -> AIMessage:
    return AIMessage(
        content="",
        tool_calls=[{"name": name, "args": args, "id": f"call_{uuid.uuid4().hex[:8]}", "type": "tool_call"}],
        usage_metadata={"input_tokens": 420, "output_tokens": 28, "total_tokens": 448},
    )


def _say(text: str) -> AIMessage:
    return AIMessage(content=text, usage_metadata={"input_tokens": 610, "output_tokens": 60, "total_tokens": 670})


class MockToolCallingModel:
    """Acts like model.bind_tools(tools): reads the conversation, returns either tool calls or a final answer."""

    def bind_tools(self, tools):
        return self

    def invoke(self, messages) -> AIMessage:
        question = next((m.content for m in messages if isinstance(m, HumanMessage)), "")
        done = _tool_results(messages)
        inv_match = re.search(r"INV-\d+", question.upper())

        if not inv_match:  # a contract question, no invoice: one lookup is enough
            vendor = next((v for v in ("Northwind", "Contoso", "Fabrikam") if v.lower() in question.lower()), None)
            if vendor and "search_contracts" not in done:
                return _call("search_contracts", {"vendor": vendor})
            if vendor:
                c = done["search_contracts"].get("contracts", [{}])[0]
                return _say(f"{c.get('vendor')} contract {c.get('contract_id')}: {c.get('rate_per_unit')} INR per unit, "
                            f"payment in {c.get('payment_days')} days, max {c.get('max_monthly_units')} units a month.")
            return _say("Please share an invoice id (for example INV-1043) or a vendor name.")

        inv_id = inv_match.group(0)
        if "get_invoice" not in done:
            return _call("get_invoice", {"invoice_id": inv_id})
        if not done["get_invoice"].get("ok"):
            return _say(f"I could not find {inv_id}: {done['get_invoice'].get('message')}")
        vendor = done["get_invoice"]["invoice"]["vendor"]
        if "search_contracts" not in done:
            return _call("search_contracts", {"vendor": vendor})
        contract_id = done["search_contracts"]["contracts"][0]["contract_id"]
        if "compare_terms" not in done:
            return _call("compare_terms", {"invoice_id": inv_id, "contract_id": contract_id})
        cmp = done["compare_terms"]
        if cmp.get("compliant"):
            return _say(f"{inv_id} matches contract {contract_id}. No exception needed; it can go to payment.")
        fields = ", ".join(i["field"] for i in cmp["issues"])
        if "create_exception_ticket" not in done:
            sev = "high" if cmp["estimated_overcharge_inr"] > 20000 else "medium"
            return _call("create_exception_ticket", {
                "invoice_id": inv_id, "reason": f"{inv_id} breaks {contract_id} on: {fields}", "severity": sev})
        t = done["create_exception_ticket"]
        if t.get("ok"):
            return _say(f"{inv_id} breaks contract {contract_id} on {fields} "
                        f"(about {cmp['estimated_overcharge_inr']:,.0f} INR over). Ticket {t['ticket_id']} raised.")
        return _say(f"{inv_id} breaks contract {contract_id} on {fields}. "
                    f"The ticket was not raised: {t.get('message', 'rejected by the manager')}.")


def get_model(tools):
    """Return a tool-calling model. Same interface in mock and live mode."""
    mode = os.getenv("MODE", "mock").lower()  # CHANGE: set MODE=live in .env when Azure OpenAI is ready
    if mode != "live":
        return MockToolCallingModel().bind_tools(tools)
    from langchain_openai import AzureChatOpenAI  # pip install langchain-openai

    llm = AzureChatOpenAI(
        azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        temperature=0,  # agents decide; decisions should repeat
    )
    return llm.bind_tools(tools)
