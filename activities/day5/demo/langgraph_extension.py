"""Optional dependency: actual LangGraph conditional edges; offline specialist functions."""
from typing import TypedDict
from langgraph.graph import StateGraph,START,END
class State(TypedDict):
    amount:int
    evidence:str
    status:str
def retrieve(s):return {"evidence":"FIN-POL-2026 §4"}
def assess(s):return {"status":"awaiting_approval" if s["amount"]>50000 else "completed"}
def propose(s):return {"status":"awaiting_approval"}  # no write in graph
g=StateGraph(State);g.add_node("retriever",retrieve);g.add_node("analyst",assess);g.add_node("actioner",propose)
g.add_edge(START,"retriever");g.add_edge("retriever","analyst")
g.add_conditional_edges("analyst",lambda s:"actioner" if s["status"]=="awaiting_approval" else END)
g.add_edge("actioner",END)
if __name__=="__main__":
    app=g.compile();print(app.get_graph().draw_mermaid());print(app.invoke({"amount":75000,"evidence":"","status":""}))
