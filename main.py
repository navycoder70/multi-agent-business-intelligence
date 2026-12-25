"""Pusula: reproducible quarterly retail reviews."""
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from typing import Literal, TypedDict

from fastapi import FastAPI
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel

# Six monthly unit counts, synthetic and independent of employer data.
DATA = {
    "Ankara": {"Denim": [420,410,400,380,330,280], "Outdoor": [195,204,221,235,248,270], "Basic": [310,306,315,320,318,321]},
    "İzmir": {"Denim": [300,310,316,320,335,347], "Outdoor": [265,263,250,240,210,185], "Basic": [200,210,214,225,236,240]},
}


class Request(BaseModel):
    city: Literal["Ankara", "İzmir"]
    approve: bool = False


class State(TypedDict, total=False):
    city: str
    approve: bool
    series: dict[str, list[int]]
    changes: dict[str, int]
    forecasts: dict[str, int]
    bars: list[int]
    valid: bool
    report: dict


def sql(s):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE sales(city TEXT, category TEXT, month INT, units INT)")
        db.executemany("INSERT INTO sales VALUES (?,?,?,?)",
                       [(c,k,i,x) for c,items in DATA.items() for k,row in items.items()
                        for i,x in enumerate(row,1)])
        result = {}
        for k,x in db.execute("SELECT category,units FROM sales WHERE city=? ORDER BY category,month",(s["city"],)):
            result.setdefault(k,[]).append(x)
        return {"series": result}


def analysis(s):
    return {"changes": {k: sum(r[3:])-sum(r[:3]) for k,r in s["series"].items()}}


def forecast(s):
    return {"forecasts": {k: round(sum(r[-3:])/3) for k,r in s["series"].items()}}


def chart(s):
    return {"bars": [sum(month) for month in zip(*s["series"].values())]}


def validate(s):
    rows = DATA[s["city"]]
    valid = (s["series"] == rows and all(len(r)==6 and min(r)>=0 for r in rows.values())
             and s["bars"] == [sum(r[i] for r in rows.values()) for i in range(6)]
             and s["changes"] == {k: sum(r)-2*sum(r[:3]) for k,r in rows.items()}
             and s["forecasts"] == {k: (sum(r[3:])+1)//3 for k,r in rows.items()})
    return {"valid": valid}


def report(s):
    return {"report": {"city": s["city"], "q2_units": sum(s["bars"][3:]),
                       "declining": [k for k,v in s["changes"].items() if v<0],
                       "july_estimate": sum(s["forecasts"].values())}}


def supervisor(s):
    return "report" if s["valid"] and s["approve"] else END


flow = StateGraph(State)
for fn in (sql,analysis,forecast,chart,validate,report):
    flow.add_node(fn.__name__,fn)
flow.add_edge(START,"sql")
for name in ("analysis","forecast","chart"):
    flow.add_edge("sql", name)
flow.add_edge(["analysis","forecast","chart"], "validate")
flow.add_conditional_edges("validate", supervisor, ["report",END])
flow.add_edge("report", END)
graph = flow.compile()
app = FastAPI(title="Pusula")


@app.post("/review")
def review(request: Request):
    return graph.invoke(request.model_dump())


if __name__ == "__main__":
    cases = {city: review(Request(city=city)) for city in DATA}
    Path(sys.argv[1]).write_text("const scenarios = "+json.dumps(cases,ensure_ascii=False)+";\n",encoding="utf8")
