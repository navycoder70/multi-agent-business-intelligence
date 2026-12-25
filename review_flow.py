"""Checkpointed review with a bounded run and observable tool events."""
from time import perf_counter
from uuid import uuid4
from pathlib import Path
import json
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt
from langgraph.graph import START, END, StateGraph
from main import State, Request, sql, analysis, chart, forecast, validate, report


def approval(state):
    decision = interrupt({"city":state["city"],"changes":state["changes"],"forecast":state["forecasts"]})
    return {"approve": decision is True}


def run(city, approve, before_tool=None):
    graph = StateGraph(State)
    events = []
    start = perf_counter()

    def record(name, result, **extra):
        events.append({**extra,"step":name,"elapsed_ms":round((perf_counter()-start)*1000,3),"result":result})

    def instrument(fn):
        def call(state):
            began = perf_counter()
            for attempt in (1, 2):
                try:
                    if before_tool:
                        before_tool(fn.__name__)
                    output = fn(state)
                    break
                except TimeoutError:
                    if attempt==2 or fn is not sql:
                        raise
            record(fn.__name__,output,input=dict(state),attempts=attempt,
                   duration_ms=round((perf_counter()-began)*1000,4),model_calls=0)
            return output
        return call

    for tool in (sql,analysis,forecast,chart,validate,approval,report):
        graph.add_node(tool.__name__, instrument(tool))
    graph.add_edge(START,"sql")
    for branch in ("analysis","forecast","chart"):
        graph.add_edge("sql",branch)
    graph.add_edge(["analysis","forecast","chart"],"validate")
    graph.add_conditional_edges("validate",lambda s:"approval" if s["valid"] else END)
    graph.add_conditional_edges("approval",lambda s:"report" if s["approve"] else END)
    graph.add_edge("report",END)
    app = graph.compile(checkpointer=InMemorySaver())
    config = {"configurable":{"thread_id":str(uuid4())},"recursion_limit":10}
    preview = app.invoke(Request(city=city).model_dump(),config)
    if "__interrupt__" not in preview:
        return events
    record("pause",preview["__interrupt__"][0].value)
    response = approve(preview["__interrupt__"][0].value)
    app.invoke(Command(resume=response),config)
    return events


if __name__=="__main__":
    data = {city:run(city,lambda _:True) for city in ("Ankara","İzmir")}
    Path("timeline.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
