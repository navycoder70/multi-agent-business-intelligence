# Pusula | Retail review with LangGraph

[Interactive review](https://navycoder70.github.io/demo.html?project=pusula&lang=en) · [Türkçe demo](https://navycoder70.github.io/demo.html?project=pusula&lang=tr)

Which categories lost volume this quarter? Switch cities to see the decline move from Denim to Outdoor. Reconcile quarterly totals, inspect the July baseline and approve a report.

A deterministic prototype for multi-agent orchestration. The nodes are Python functions, with no autonomous LLM or external service. SQLite reads six months of fictional unit sales. LangGraph runs quarter comparison, forecasting and chart aggregation in parallel. Validation reconciles all outputs with the fixtures. A conditional supervisor permits report generation only on valid, approved runs.

## Run with Python 3.12

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app
```

Open [Swagger](http://localhost:8000/docs) and POST to /review with `{"city":"Ankara"}`. Repeat with `"approve":true` to include the report. Approval is a request flag for a stateless demo. A production approval workflow would need reviewer identity, persistence and versioned inputs.

The portfolio uses precomputed previews from `python main.py scenarios.js` and builds the download locally. The estimate is the sum of rounded category averages for April through June. It ignores seasonality and has no accuracy guarantee.

## Checkpointed workflow

Run `python review_flow.py` for two timed traces or pass a reviewer to `run("Ankara", lambda preview: input(str(preview)) == "yes")`. LangGraph interrupts after validation and resumes a per-run in-memory checkpoint. Rejection skips the report. Tests verify that SQL runs only once. The trace fixture uses explicit automated approval and elapsed milliseconds since the start of each run. This local workflow uses deterministic functions and a ten-step recursion limit. It is separate from the stateless HTTP preview.

[Explore an execution](https://navycoder70.github.io/en/projects/pusula/)
