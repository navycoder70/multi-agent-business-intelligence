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
