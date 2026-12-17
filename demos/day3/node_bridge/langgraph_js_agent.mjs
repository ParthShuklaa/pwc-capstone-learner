// MERN bridge · the SAME graph in LangGraph.js (stretch task for MERN learners)
// Run:  cd node_bridge && npm install && node langgraph_js_agent.mjs
//
// Python                         JavaScript
// StateGraph(AgentState)     ->  new StateGraph(State)
// Annotated[list, add]       ->  Annotation<...>({ reducer })
// Pydantic model             ->  zod schema
// interrupt(payload)         ->  interrupt(payload)
// Command(resume=...)        ->  new Command({ resume: ... })
import { StateGraph, START, END, Annotation, MemorySaver, interrupt, Command } from "@langchain/langgraph";
import { z } from "zod";

const INVOICES = { "INV-1043": { vendor: "Fabrikam IT Services", rate: 2650, units: 172 } };
const CONTRACTS = { "Fabrikam IT Services": { id: "C-203", rate: 2400, maxUnits: 160 } };

// Tools done right: zod validates input, errors come back as data
const CompareInput = z.object({ invoiceId: z.string().regex(/^INV-\d+$/) });
function compareTerms(input) {
  const parsed = CompareInput.safeParse(input);
  if (!parsed.success) return { ok: false, error: "INVALID_ARGS" };
  const inv = INVOICES[parsed.data.invoiceId];
  const con = CONTRACTS[inv.vendor];
  const issues = [];
  if (inv.rate > con.rate) issues.push("rate_per_unit");
  if (inv.units > con.maxUnits) issues.push("units");
  return { ok: true, contractId: con.id, issues };
}

const State = Annotation.Root({
  invoiceId: Annotation(),
  result: Annotation(),
  approved: Annotation(),
  audit: Annotation({ reducer: (a, b) => a.concat(b), default: () => [] }), // like operator.add
});

const check = (s) => ({ result: compareTerms({ invoiceId: s.invoiceId }), audit: [`compare_terms ${s.invoiceId}`] });

const approval = (s) => {
  const decision = interrupt({ action: "create_exception_ticket", issues: s.result.issues, needsRole: "manager" });
  const approved = decision.decision === "approve" && decision.role === "manager";
  return { approved, audit: [`approval by ${decision.approver} (${decision.role}): ${approved}`] };
};

const ticket = (s) => ({ audit: [s.approved ? "ticket EXC-0001 created" : "ticket not created"] });

const graph = new StateGraph(State)
  .addNode("check", check)
  .addNode("approval", approval)
  .addNode("ticket", ticket)
  .addEdge(START, "check")
  .addConditionalEdges("check", (s) => (s.result.issues.length ? "approval" : END), ["approval", END])
  .addEdge("approval", "ticket")
  .addEdge("ticket", END)
  .compile({ checkpointer: new MemorySaver() });

const config = { configurable: { thread_id: "js-1" } };
const first = await graph.invoke({ invoiceId: "INV-1043" }, config);  // CHANGE: try another invoice id
console.log("Paused for approval:", JSON.stringify(first.__interrupt__?.[0]?.value));

const done = await graph.invoke(new Command({ resume: { decision: "approve", approver: "meera", role: "manager" } }), config);
console.log("Audit:", done.audit);
