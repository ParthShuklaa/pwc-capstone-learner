"""Demo 0 · Agent fundamentals: a chain vs a ReAct agent loop (no LangGraph yet).

Run:  python demo0_chain_vs_agent.py
      python demo0_chain_vs_agent.py "What are Contoso's payment terms?"

A CHAIN runs fixed steps in a fixed order, whatever the question.
An AGENT loops: Reason (model picks the next tool) -> Act (run it) -> Observe (read the result) -> repeat,
until the model answers. That loop is ReAct.
"""
import json
import sys

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from agent_core.llm import SYSTEM_PROMPT, get_model
from agent_core.tools import ALL_TOOLS, RISKY_TOOLS, TOOLS_BY_NAME, compare_terms, get_invoice, search_contracts

QUESTIONS = sys.argv[1:] or ["Check invoice INV-1041 against its contract",   # CHANGE: try your own questions
                             "What are Contoso's payment terms?",
                             "Check invoice INV-1043 against its contract"]


def chain(question: str) -> str:
    """Fixed pipeline: invoice -> contract -> compare. Breaks when the question is not about an invoice."""
    import re
    m = re.search(r"INV-\d+", question.upper())
    if not m:
        return "CHAIN FAILED: step 1 needs an invoice id, and this question has none."
    inv = json.loads(get_invoice.invoke({"invoice_id": m.group(0)}))["invoice"]
    con = json.loads(search_contracts.invoke({"vendor": inv["vendor"]}))["contracts"][0]
    res = json.loads(compare_terms.invoke({"invoice_id": inv["invoice_id"], "contract_id": con["contract_id"]}))
    return f"compliant={res['compliant']} issues={[i['field'] for i in res['issues']]}"


def react_agent(question: str, max_steps: int = 6) -> str:
    """The ReAct loop by hand. LangGraph will give us this loop as a graph, plus state, checkpoints and interrupts."""
    model = get_model(ALL_TOOLS)
    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(question)]
    for step in range(1, max_steps + 1):
        reply = model.invoke(messages)                      # REASON
        messages.append(reply)
        if not reply.tool_calls:
            print(f"   step {step}: model answers")
            return reply.content
        for call in reply.tool_calls:                       # ACT
            print(f"   step {step}: model calls {call['name']}({json.dumps(call['args'])})")
            if call["name"] in RISKY_TOOLS:  # a plain loop has no safe place to pause for a human
                print("   !! risky write requested and nothing stops it here. LangGraph's interrupt fixes this (Demo 8).")
                return "Stopped before the write: no approval step in a hand-written loop."
            result = TOOLS_BY_NAME[call["name"]].invoke(call["args"])
            messages.append(ToolMessage(result, name=call["name"], tool_call_id=call["id"]))  # OBSERVE
    return "Stopped at the step limit."


for q in QUESTIONS:
    print(f"\nQ: {q}")
    print(" CHAIN :", chain(q))
    print(" AGENT :")
    print("   ->", react_agent(q))

print("\nTakeaway: use a chain when the steps never change; use an agent when the next step depends on what it just saw.")
