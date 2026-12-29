"""Data cleaning, KPI logic and PDF export."""
from io import BytesIO
import pandas as pd
from matplotlib.figure import Figure
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Image, Spacer

CURRENCY = "$"  # change to "₹" if your amounts are in rupees

def load(path="data/clean_dataset.csv", regions="data/customer_regions.csv"):
    df = pd.read_csv(path)
    start = len(df)
    df = df.drop_duplicates("Transaction ID")
    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], errors="coerce")
    for c in ["Price Per Unit", "Quantity", "Total Spent"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["Total Spent"] = df["Total Spent"].fillna(df["Price Per Unit"] * df["Quantity"])
    df = df.dropna(subset=["Transaction Date", "Customer ID", "Total Spent"])
    df = df[df["Total Spent"] > 0].copy()
    removed = start - len(df)
    df["Category"] = df["Category"].fillna("Unknown")
    df["Month"] = df["Transaction Date"].dt.to_period("M").dt.to_timestamp()
    df = df.merge(pd.read_csv(regions), on="Customer ID", how="left")
    df[["Region", "City"]] = df[["Region", "City"]].fillna("Unknown")
    # Segment and first purchase use full history, so filters don't redefine them
    spend = df.groupby("Customer ID")["Total Spent"].sum()
    seg = pd.qcut(spend.rank(method="first"), 3, labels=["Low value", "Mid value", "High value"])
    df["Segment"] = df["Customer ID"].map(seg.astype(str))
    df["First Purchase"] = df.groupby("Customer ID")["Transaction Date"].transform("min")
    return df, removed

def churn_by_month(d, days, end):
    """Share of customers seen so far who have not bought in the last `days` days."""
    rows = []
    for m in pd.date_range(d["Month"].min(), end, freq="MS"):
        cut = min(m + pd.offsets.MonthEnd(0), end)
        last = d[d["Transaction Date"] <= cut].groupby("Customer ID")["Transaction Date"].max()
        if len(last):
            lost = int(((cut - last).dt.days > days).sum())
            rows.append((m, lost, len(last), 100 * lost / len(last)))
    return pd.DataFrame(rows, columns=["Month", "Churned", "Customers", "Churn %"])

def kpis(d, start, end, days, spend):
    revenue, orders = d["Total Spent"].sum(), d["Transaction ID"].nunique()
    new = d.loc[d["First Purchase"].between(start, end), "Customer ID"].nunique()
    months = len(pd.period_range(start, end, freq="M"))
    churn = churn_by_month(d, days, end)
    return {
        "Total revenue": f"{CURRENCY}{revenue:,.0f}",
        "Customer acquisition cost": f"{CURRENCY}{spend * months / new:,.2f}" if new else "No new customers",
        "Churn rate": f"{churn['Churn %'].iloc[-1]:.1f}%" if len(churn) else "n/a",
        "Average order value": f"{CURRENCY}{revenue / orders:,.2f}" if orders else "n/a",
    }

def make_pdf(d, k, subtitle):
    s, out = getSampleStyleSheet(), BytesIO()
    safe = subtitle.replace("&", "&amp;")
    story = [Paragraph("Interactive Business Dashboard &amp; KPI Visualizations", s["Title"]),
             Paragraph(safe, s["Normal"]), Spacer(1, 10),
             Table([[n, v] for n, v in k.items()], colWidths=[220, 180],
                   style=[("GRID", (0, 0), (-1, -1), .5, "#999999")])]
    for title, col, kind in [("Monthly revenue", "Month", "area"), ("Revenue by category", "Category", "bar"),
                             ("Revenue by region", "Region", "bar")]:
        g = d.groupby(col)["Total Spent"].sum()
        fig = Figure(figsize=(7, 2.6 if col != "Category" else 3), layout="constrained")
        ax = fig.subplots()
        if kind == "area":
            ax.fill_between(g.index, g.values, color="#2563eb", alpha=.4)
            ax.plot(g.index, g.values, color="#2563eb")
        else:
            g = g.sort_values()
            ax.barh(g.index.astype(str), g.values, color="#2563eb")
        ax.set_title(title)
        png = BytesIO()
        fig.savefig(png, format="png", dpi=160)
        png.seek(0)
        story += [Spacer(1, 10), Image(png, width=500, height=500 * fig.get_figheight() / 7)]
    story.append(Paragraph("Regions are sample data. CAC uses an assumed marketing spend.", s["Italic"]))
    SimpleDocTemplate(out, pagesize=A4).build(story)
    return out.getvalue()
