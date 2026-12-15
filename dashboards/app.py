"""Maleo BI dashboards (Streamlit) — runs on the local DuckDB warehouse.

Pages: Executive Overview · Social Commerce · Creative Intelligence ·
Marketing Funnel · Pipeline Monitoring.
Data: synthetic. Run: streamlit run dashboards/app.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
import sys  # noqa: E402

sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="FM/ · Maleo Analytics Dashboards", layout="wide", initial_sidebar_state="expanded")

# FM/ design tokens (silver-white canvas, graphite ink, emerald signal)
st.markdown("""
<style>
:root { --canvas:#f2f4f3; --paper:#fbfcfb; --ink:#101714; --soft:#46514c; --muted:#6e7974;
        --signal:#0d6b48; --signal-deep:#064832; --wash:#dcece5; --line:rgba(16,23,20,.09); }
.stApp { background: var(--canvas); color: var(--ink); }
h1, h2, h3 { font-family: 'Geist', 'Segoe UI', sans-serif; color: var(--ink); letter-spacing: -0.02em; }
div[data-testid="stMetric"] { background: var(--paper); border: 1px solid var(--line); border-radius: 14px; padding: 14px 18px; }
div[data-testid="stMetricLabel"] { color: var(--muted); font-family: 'Geist Mono', monospace; font-size: 12px; }
section[data-testid="stSidebar"] { background: var(--paper); border-right: 1px solid var(--line); }
.fm-kicker { font-family: 'Geist Mono', monospace; font-size: 12px; color: var(--signal); letter-spacing: .12em; text-transform: uppercase; }
.fm-sub { color: var(--soft); margin-top: -8px; }
</style>
""", unsafe_allow_html=True)

ACCENT = "#0d6b48"
PALETTE = ["#0d6b48", "#285573", "#8d601c", "#46514c", "#064832", "#6e7974"]


@st.cache_data
def load_data(scale: str = "small"):
    from src.warehouse.local_warehouse import build_warehouse

    csv_dir = ROOT / "data" / "synthetic" / scale
    con = build_warehouse(str(ROOT / f"analytics_{scale}.duckdb"), str(csv_dir))
    fact = con.execute("""
        SELECT f.*, c.content_pillar, c.content_type, c.content_objective, c.template,
               c.caption_tonality, c.footage_category, c.funnel_stage, c.is_paid, c.publish_hour,
               c.gmv_max_status, c.content_category,
               p.product_name, p.category_id, pc.category_name,
               b.brand_name, pl.platform
        FROM silver.fact_content_performance f
        LEFT JOIN silver.dim_content c ON f.content_id = c.content_id
        LEFT JOIN read_csv_auto(?) p ON f.product_id = p.product_id
        LEFT JOIN read_csv_auto(?) pc ON p.category_id = pc.category_id
        LEFT JOIN read_csv_auto(?) b ON f.brand_id = b.brand_id
        LEFT JOIN read_csv_auto(?) pl ON CAST(f.platform_id AS INTEGER) = CAST(pl.platform_id AS INTEGER)
    """, [str(csv_dir / "dim_product.csv"), str(csv_dir / "dim_product_category.csv"),
          str(csv_dir / "dim_brand.csv"), str(csv_dir / "dim_platform.csv")]).df()
    fact["date"] = pd.to_datetime(fact["date"])
    quality = pd.DataFrame()
    qpath = ROOT / "docs" / "benchmarks" / f"quality_{scale}.json"
    if qpath.exists():
        quality = pd.read_json(qpath)
    return fact, quality


def kpi_card(col, label: str, value: str, help_text: str | None = None):
    col.metric(label, value, help=help_text)


def fmt_currency(v: float) -> str:
    if pd.isna(v):
        return "—"
    if abs(v) >= 1e9:
        return f"Rp {v/1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"Rp {v/1e6:.2f}M"
    return f"Rp {v:,.0f}"


def fmt_pct(v: float) -> str:
    return "—" if pd.isna(v) else f"{v*100:.2f}%"


def ratio(num, den, mult=1.0):
    if den is None or pd.isna(den) or den == 0:
        return float("nan")
    return float(num) / float(den) * mult


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")
    st.sidebar.caption("Synthetic data — all values fictional.")
    min_d, max_d = df["date"].min().date(), df["date"].max().date()
    date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
    if isinstance(date_range, tuple) and len(date_range) == 2:
        df = df[(df["date"].dt.date >= date_range[0]) & (df["date"].dt.date <= date_range[1])]

    def multi(label: str, col: str):
        nonlocal df
        options = sorted(df[col].dropna().unique().tolist())
        chosen = st.sidebar.multiselect(label, options, default=[])
        if chosen:
            df = df[df[col].isin(chosen)]

    multi("Brand", "brand_name")
    multi("Platform", "platform")
    multi("Product category", "category_name")
    multi("Content pillar", "content_pillar")
    multi("Content type", "content_type")
    multi("Campaign", "campaign_id")
    paid = st.sidebar.selectbox("Organic / Paid", ["All", "Organic", "Paid"])
    if paid == "Organic":
        df = df[df["is_paid"] == 0]
    elif paid == "Paid":
        df = df[df["is_paid"] == 1]
    return df


def page_executive(df: pd.DataFrame):
    st.markdown('<div class="fm-kicker">FM / MALEO · EXECUTIVE OVERVIEW</div>', unsafe_allow_html=True)
    st.title("Executive Overview")
    st.caption("Synthetic social-commerce dataset · reference implementation")
    views, impr, clicks = df["views"].sum(), df["product_impressions"].sum(), df["product_clicks"].sum()
    orders, buyers, units = df["orders"].sum(), df["buyers"].sum(), df["units_sold"].sum()
    gmv, revenue, refunds = df["gmv"].sum(), df["revenue"].sum(), df["refunds"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    kpi_card(c1, "GMV", fmt_currency(gmv))
    kpi_card(c2, "Revenue (net)", fmt_currency(revenue))
    kpi_card(c3, "Orders", f"{orders:,.0f}")
    kpi_card(c4, "Buyers", f"{buyers:,.0f}")
    kpi_card(c5, "Units Sold", f"{units:,.0f}")
    c6, c7, c8, c9, c10 = st.columns(5)
    kpi_card(c6, "Product CTR", fmt_pct(ratio(clicks, impr)), "clicks / impressions")
    kpi_card(c7, "GPM", fmt_currency(ratio(gmv, views, 1000)), "GMV per 1,000 views")
    kpi_card(c8, "Click-to-Order", fmt_pct(ratio(orders, clicks)), "orders / clicks")
    kpi_card(c9, "Engagement Rate", fmt_pct(ratio(df["engagement_total"].sum(), views)), "engagement / views")
    kpi_card(c10, "Refund Rate", fmt_pct(ratio(refunds, gmv)), "refunds / GMV")

    daily = df.groupby("date", as_index=False).agg(gmv=("gmv", "sum"), revenue=("revenue", "sum"))
    fig = px.line(daily, x="date", y=["gmv", "revenue"], title="GMV & Revenue Trend",
                  color_discrete_sequence=PALETTE)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        by_brand = df.groupby("brand_name", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        st.plotly_chart(px.bar(by_brand, x="brand_name", y="revenue", title="Revenue by Brand",
                               color_discrete_sequence=[ACCENT]), use_container_width=True)
    with col2:
        by_pillar = df.groupby("content_pillar", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        st.plotly_chart(px.bar(by_pillar, x="content_pillar", y="revenue", title="Revenue by Content Pillar",
                               color_discrete_sequence=[PALETTE[1]]), use_container_width=True)

    top = df.groupby(["content_id", "content_pillar"], as_index=False).agg(gmv=("gmv", "sum"), views=("views", "sum")).nlargest(10, "gmv")
    st.subheader("Top Content by GMV")
    st.dataframe(top, use_container_width=True)


def page_social_commerce(df: pd.DataFrame):
    st.title("Social Commerce Performance")
    st.caption("Synthetic data — reference implementation")
    col1, col2 = st.columns(2)
    with col1:
        daily = df.groupby("date", as_index=False)["gmv"].sum()
        st.plotly_chart(px.line(daily, x="date", y="gmv", title="Daily GMV", color_discrete_sequence=[ACCENT]), use_container_width=True)
    with col2:
        weekly = df.set_index("date").resample("W")["gmv"].sum().reset_index()
        st.plotly_chart(px.bar(weekly, x="date", y="gmv", title="Weekly GMV", color_discrete_sequence=[PALETTE[3]]), use_container_width=True)

    monthly = df.set_index("date").resample("ME").agg(gmv=("gmv", "sum"), revenue=("revenue", "sum"), refunds=("refunds", "sum")).reset_index()
    st.plotly_chart(px.bar(monthly, x="date", y=["revenue", "refunds"], title="Revenue vs Refunds", barmode="group",
                           color_discrete_sequence=PALETTE), use_container_width=True)

    prod = df.groupby(["product_name", "category_name"], as_index=False).agg(
        views=("views", "sum"), impressions=("product_impressions", "sum"), clicks=("product_clicks", "sum"),
        orders=("orders", "sum"), gmv=("gmv", "sum"), revenue=("revenue", "sum"), refunds=("refunds", "sum"))
    prod["ctr"] = prod.apply(lambda r: ratio(r["clicks"], r["impressions"]), axis=1)
    prod["c2o"] = prod.apply(lambda r: ratio(r["orders"], r["clicks"]), axis=1)
    prod["gpm"] = prod.apply(lambda r: ratio(r["gmv"], r["views"], 1000), axis=1)
    prod["refund_rate"] = prod.apply(lambda r: ratio(r["refunds"], r["gmv"]), axis=1)
    prod["contribution"] = prod["gmv"] / prod["gmv"].sum()

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(px.scatter(prod, x="ctr", y="c2o", size="gmv", color="category_name", title="CTR vs Click-to-Order",
                                   hover_name="product_name"), use_container_width=True)
    with col2:
        st.plotly_chart(px.histogram(prod, x="gpm", nbins=25, title="GPM Distribution", color_discrete_sequence=[PALETTE[2]]), use_container_width=True)

    paid = df.groupby("is_paid", as_index=False).agg(views=("views", "sum"), clicks=("product_clicks", "sum"), orders=("orders", "sum"), gmv=("gmv", "sum"), ad_spend=("ad_spend", "sum"))
    paid["label"] = paid["is_paid"].map({0: "Organic", 1: "Paid"})
    st.plotly_chart(px.bar(paid, x="label", y="gmv", title="Paid vs Organic GMV", color="label", color_discrete_sequence=PALETTE), use_container_width=True)

    st.subheader("Product Performance")
    st.dataframe(prod.sort_values("gmv", ascending=False).head(30), use_container_width=True)


def page_creative(df: pd.DataFrame):
    st.title("Creative Intelligence")
    st.caption("Synthetic data — associations only, not causal claims")

    def agg(col: str) -> pd.DataFrame:
        g = df.groupby(col, as_index=False).agg(n=("content_id", "nunique"), views=("views", "sum"),
                                                impressions=("product_impressions", "sum"), clicks=("product_clicks", "sum"),
                                                orders=("orders", "sum"), gmv=("gmv", "sum"), completed=("completed_views", "sum"))
        g["ctr"] = g.apply(lambda r: ratio(r["clicks"], r["impressions"]), axis=1)
        g["gpm"] = g.apply(lambda r: ratio(r["gmv"], r["views"], 1000), axis=1)
        g["completion"] = g.apply(lambda r: ratio(r["completed"], r["views"]), axis=1)
        return g

    pillar = agg("content_pillar")
    st.plotly_chart(px.bar(pillar.sort_values("gpm", ascending=False), x="content_pillar", y="gpm", title="GPM by Content Pillar",
                           color_discrete_sequence=[ACCENT]), use_container_width=True)

    df = df.copy()
    df["duration_bucket"] = pd.cut(df["video_duration_sec"], bins=[0, 15, 30, 60, 120, 999], labels=["<=15s", "16-30s", "31-60s", "61-120s", ">120s"])
    dur = agg("duration_bucket").dropna(subset=["duration_bucket"])
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(px.bar(dur, x="duration_bucket", y="completion", title="Video Duration vs Completion Rate",
                               color_discrete_sequence=[PALETTE[3]]), use_container_width=True)
    with col2:
        ton = agg("caption_tonality")
        st.plotly_chart(px.bar(ton, x="caption_tonality", y="ctr", title="Caption Tonality vs CTR",
                               color_discrete_sequence=[PALETTE[1]]), use_container_width=True)

    tpl = agg("template")
    st.plotly_chart(px.bar(tpl.sort_values("gpm", ascending=False), x="template", y="gpm", title="Template vs GPM",
                           color_discrete_sequence=[PALETTE[4]]), use_container_width=True)

    st.subheader("Creative Performance Matrix")
    matrix = df.groupby(["content_pillar", "template"], as_index=False).agg(gmv=("gmv", "sum"), views=("views", "sum"), clicks=("product_clicks", "sum"), impressions=("product_impressions", "sum"))
    matrix["gpm"] = matrix.apply(lambda r: ratio(r["gmv"], r["views"], 1000), axis=1)
    pivot = matrix.pivot_table(index="content_pillar", columns="template", values="gpm")
    st.dataframe(pivot.style.background_gradient(cmap="Blues"), use_container_width=True)


def page_funnel(df: pd.DataFrame):
    st.title("Marketing Funnel")
    st.caption("Aggregate conversion proxy — not unique-user event tracking")
    views, impr, clicks, orders = df["views"].sum(), df["product_impressions"].sum(), df["product_clicks"].sum(), df["orders"].sum()
    gmv = df["gmv"].sum()
    stages = pd.DataFrame({"stage": ["Video Views", "Product Impressions", "Product Clicks", "Orders"], "value": [views, impr, clicks, orders]})
    st.plotly_chart(px.funnel(stages, x="value", y="stage", title="Aggregate Funnel Proxy", color_discrete_sequence=[ACCENT]), use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)
    kpi_card(c1, "Impressions per View", f"{ratio(impr, views):.3f}")
    kpi_card(c2, "Product CTR", fmt_pct(ratio(clicks, impr)))
    kpi_card(c3, "Click-to-Order", fmt_pct(ratio(orders, clicks)))
    kpi_card(c4, "GMV per View", fmt_currency(ratio(gmv, views)))

    dim = st.selectbox("Breakdown by", ["product_name", "content_pillar", "creator_id", "campaign_id", "content_objective"])
    g = df.groupby(dim, as_index=False).agg(views=("views", "sum"), impressions=("product_impressions", "sum"), clicks=("product_clicks", "sum"), orders=("orders", "sum"), gmv=("gmv", "sum"))
    g["ctr"] = g.apply(lambda r: ratio(r["clicks"], r["impressions"]), axis=1)
    g["c2o"] = g.apply(lambda r: ratio(r["orders"], r["clicks"]), axis=1)
    g["gmv_per_view"] = g.apply(lambda r: ratio(r["gmv"], r["views"]), axis=1)
    st.dataframe(g.sort_values("gmv", ascending=False).head(30), use_container_width=True)

    st.subheader("Funnel Segments (median split)")
    seg = df.copy()
    seg["c2o"] = seg.apply(lambda r: ratio(r["orders"], r["product_clicks"]), axis=1)
    seg["seg_views"] = (seg["views"] >= seg["views"].median()).map({True: "High views", False: "Low views"})
    seg["seg_c2o"] = (seg["c2o"] >= seg["c2o"].median()).map({True: "High conversion", False: "Low conversion"})
    tab = seg.groupby(["seg_views", "seg_c2o"], as_index=False).agg(n=("content_id", "count"), gmv=("gmv", "sum"))
    st.dataframe(tab, use_container_width=True)


def page_monitoring(quality: pd.DataFrame):
    st.title("Data Pipeline Monitoring")
    st.caption("Static snapshot from the last local pipeline run")
    st.subheader("Data Quality Checks")
    if len(quality):
        st.dataframe(quality, use_container_width=True)
        failed = int((~quality["passed"]).sum()) if "passed" in quality else 0
        st.metric("Quality Status", "PASS" if failed == 0 else f"FAIL ({failed})")
    else:
        st.info("Run `python pipelines/run_pipeline.py --scale small` to generate quality results.")
    bench_dir = ROOT / "docs" / "benchmarks"
    rows = []
    for p in sorted(bench_dir.glob("pipeline_*.json")):
        try:
            rows.append(json.loads(p.read_text()))
        except Exception:
            pass
    if rows:
        st.subheader("Pipeline Timings")
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
    st.subheader("Warehouse Tables")
    st.code("bronze.fact_content_performance · bronze.dim_content · bronze.fact_ad_spend\nsilver.fact_content_performance · silver.dim_content · silver.fact_ad_spend\ngold.mart_daily_performance · gold.mart_product_performance · gold.mart_creative_performance · gold.mart_executive_summary")


PAGES = ["Executive Overview", "Social Commerce", "Creative Intelligence", "Marketing Funnel", "Pipeline Monitoring"]


def main():
    fact, quality = load_data("small")
    df = apply_filters(fact)
    default = PAGES.index(st.query_params.get("page", PAGES[0])) if st.query_params.get("page", PAGES[0]) in PAGES else 0
    page = st.sidebar.radio("Dashboard", PAGES, index=default)
    if page == "Executive Overview":
        page_executive(df)
    elif page == "Social Commerce":
        page_social_commerce(df)
    elif page == "Creative Intelligence":
        page_creative(df)
    elif page == "Marketing Funnel":
        page_funnel(df)
    else:
        page_monitoring(quality)


main()
