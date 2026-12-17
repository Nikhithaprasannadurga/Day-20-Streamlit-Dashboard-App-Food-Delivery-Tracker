# Day 20 – Streamlit Dashboard App: Food Delivery Tracker
Interactive historical sales dashboard for 40,000 synthetic food-delivery orders.

## Dashboard features
Date, city, restaurant type and status filters; KPI cards; monthly sales trend; sales by city and restaurant type; top 10 restaurants; detail table and filtered CSV download. Data loading is cached. Empty selections show a clear message.

## Windows PowerShell
```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
python run.py
streamlit run app.py
pytest -q
pip-audit
```
`python run.py` generates CSV data and benchmark report. `streamlit run app.py` launches the interactive app.

## Validation / tests
Checks required schema, empty data, unique IDs, valid dates, finite non-negative numeric fields, positive order value/delivery time, item count >=1 and nonblank categories. Tests cover duplicate IDs, invalid dates, negative sales, zero delivery, blank city and invalid date range.

## Design and trade-offs
Synthetic data is a learning example, not real company sales. Delivered orders form the sales basis. Cancellation rate is calculated within selected filters, so choose all statuses to see the overall cancellation rate. Benchmark measures generation, validation and aggregation, not Streamlit/browser rendering. In-memory CSV/pandas is suitable for 40k rows; larger systems should use database-side filtering, pagination and access controls.

## CI/security
GitHub Actions runs pytest, pip-audit and pipeline on pushes and pull requests. Run pip-audit locally after installing dev requirements.
