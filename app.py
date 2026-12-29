import pandas as pd
import plotly.express as px
import streamlit as st
from core import CURRENCY, load, kpis, churn_by_month, make_pdf

st.set_page_config("Business Dashboard", "📊", layout="wide")
data, removed = st.cache_data(load)()

def show(fig):
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig, width="stretch")

def total(d, by):
    return d.groupby(by, as_index=False)["Total Spent"].sum().rename(columns={"Total Spent": "Revenue"})

sb = st.sidebar
sb.header("Filters")
lo, hi = data["Transaction Date"].min().date(), data["Transaction Date"].max().date()
dates = sb.date_input("Date range", (lo, hi), lo, hi)
if len(dates) != 2:
    st.info("Pick an end date to continue.")
    st.stop()
start, end = map(pd.Timestamp, dates)
d = data
for label, col in [("Region", "Region"), ("Product category", "Category"), ("Customer segment", "Segment")]:
    opts = sorted(data[col].unique())
    d = d[d[col].isin(sb.multiselect(label, opts, default=opts))]
history = d[d["Transaction Date"] <= end]  # churn needs purchases before the start date
d = history[history["Transaction Date"] >= start]
sb.header("Assumptions")
spend = sb.number_input(f"Marketing spend per month ({CURRENCY})", 0, value=500, step=100)
days = sb.slider("Churned after days without purchase", 7, 90, 14)
sb.caption("Theme: ⋮ menu → Settings → Light or Dark")

st.title("Interactive Business Dashboard & KPI Visualizations")
st.caption(f"{len(d):,} transactions, {start:%d %b %Y} to {end:%d %b %Y}. "
           f"{removed} invalid rows removed. Regions are sample data.")
if d.empty:
    st.warning("No data matches these filters. Widen the date range or add selections.")
    st.stop()

k = kpis(history, start, end, days, spend)
# Revenue and AOV cover only the selected period; churn uses history up to the end date
k.update({n: v for n, v in kpis(d, start, end, days, spend).items() if n in ("Total revenue", "Average order value")})
for box, (name, value) in zip(st.columns(4), k.items()):
    box.metric(name, value, border=True)

overview, customers, drill = st.tabs(["Sales", "Customers", "Drill-down"])
with overview:
    show(px.area(total(d, "Month"), x="Month", y="Revenue", title="Monthly revenue trend", markers=True))
    left, right = st.columns([3, 2])
    with left:
        geo = d.dropna(subset=["Lat", "Lon"]).groupby(["City", "Lat", "Lon"], as_index=False)["Total Spent"].sum()
        dark = st.context.theme.type == "dark"
        show(px.density_map(geo, lat="Lat", lon="Lon", z="Total Spent", radius=45, hover_name="City",
                            center=dict(lat=21, lon=79), zoom=3.3, title="Geographic sales heatmap",
                            map_style="carto-darkmatter" if dark else "carto-positron"))
    with right:
        show(px.bar(total(d, "Category").sort_values("Revenue"), x="Revenue", y="Category",
                    orientation="h", title="Revenue by product category"))
with customers:
    month = d.groupby("Month")["Customer ID"].nunique().rename("Active")
    new = history[history["First Purchase"] >= start].drop_duplicates("Customer ID")
    new = new.groupby(new["First Purchase"].dt.to_period("M").dt.to_timestamp()).size()
    acq = month.to_frame().assign(New=new).fillna({"New": 0}).reset_index()
    show(px.bar(acq, x="Month", y=["Active", "New"], barmode="group", title="Customer acquisition: new and active"))
    churn = churn_by_month(history, days, end)
    churn = churn[churn["Month"] >= start.to_period("M").to_timestamp()]
    show(px.line(churn, x="Month", y="Churn %", hover_data=["Churned", "Customers"],
                 markers=True, title=f"Churn: inactive for more than {days} days"))
    show(px.pie(total(d, "Segment"), names="Segment", values="Revenue", hole=.5, title="Revenue by segment"))
with drill:
    x = d.assign(Year=d["Month"].dt.year.astype(str), MonthName=d["Month"].dt.strftime("%m %b"))
    levels = [("Year", "Year"), ("Month", "MonthName"), ("Region", "Region"), ("Category", "Category")]
    nxt = None
    for box, (label, col) in zip(st.columns(4), levels):
        choice = box.selectbox(label, ["All"] + sorted(x[col].unique()))
        if choice == "All":
            nxt = nxt or col
        else:
            x = x[x[col] == choice]
    by = nxt or "Item"
    show(px.bar(total(x, by), x=by, y="Revenue", title=f"Revenue by {by.replace('MonthName', 'month').lower()}"))
    st.dataframe(x[["Transaction Date", "Customer ID", "Region", "Category", "Item", "Quantity", "Total Spent"]],
                 hide_index=True, width="stretch")

sb.header("Export")
if sb.button("Prepare PDF"):
    sub = f"{start:%d %b %Y} to {end:%d %b %Y}, filtered view"
    sb.download_button("Download PDF", make_pdf(d, k, sub), "dashboard.pdf", "application/pdf")
