# Interactive Business Dashboard & KPI Visualizations

## Run locally (Python 3.11+)
    python -m venv venv
    venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    streamlit run app.py
Run from the project folder, then open http://localhost:8501.

## Files
`app.py` (interface), `core.py` (cleaning, KPIs, PDF), `data/` (CSVs), `dashboard_export.pdf` (sample export).

## How the numbers are defined
| Metric | Definition |
|---|---|
| Total revenue | Sum of Total Spent |
| Average order value | Revenue / unique transactions |
| CAC | Monthly spend x calendar months selected / customers whose first purchase is in the range |
| Churn rate | Customers inactive longer than N days / customers seen so far, at the end date |
| Segment | Customers split into thirds by lifetime spend |

**Assumptions, state these in your viva:**
- The dataset has no regions, so `data/customer_regions.csv` assigns sample cities. Replace it with real data if you have it.
- It has no marketing cost, so spend is an input (default 500 per month).
- Churn and CAC respect the region, category and segment filters.
- First purchase is taken from the full dataset, whatever filters are applied.

## Theme and PDF
Switch theme from the ⋮ menu → Settings. Click **Prepare PDF**, then **Download PDF** to export the filtered view.
The PDF has KPIs, revenue trend, category and region charts (not the interactive map).

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository and upload everything in this folder, including `data/` and `.streamlit/`.
2. Sign in at https://share.streamlit.io with GitHub.
3. Choose **Create app**, select the repository and branch, set the main file to `app.py`.
4. Click **Deploy**. Later pushes to GitHub update the app.

Check you are allowed to publish the data before making the repository public.
