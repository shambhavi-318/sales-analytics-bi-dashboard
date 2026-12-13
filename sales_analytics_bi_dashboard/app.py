import sqlite3
from pathlib import Path
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sales Analytics BI Dashboard", page_icon="📊", layout="wide")

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "sales_analytics.db"
DEFAULT_CSV = DATA_DIR / "sales_data.csv"

REQUIRED_COLUMNS = [
    "order_id", "order_date", "customer_id", "product", "category", "region",
    "sales_channel", "quantity", "unit_price", "discount_pct", "revenue", "cost", "profit"
]

@st.cache_data
def load_csv(file_bytes=None):
    if file_bytes is not None:
        from io import BytesIO
        return pd.read_csv(BytesIO(file_bytes))
    return pd.read_csv(DEFAULT_CSV)

def clean_data(raw):
    """Clean column names, types, missing values, and duplicate orders."""
    df = raw.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    missing_columns = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_columns:
        raise ValueError("Missing required columns: " + ", ".join(missing_columns))

    df = df[REQUIRED_COLUMNS].copy()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    numeric_cols = ["quantity", "unit_price", "discount_pct", "revenue", "cost", "profit"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove rows that cannot be analysed reliably.
    df = df.dropna(subset=["order_id", "order_date", "product", "quantity", "revenue"])
    df = df.drop_duplicates(subset=["order_id"], keep="last")

    text_cols = ["order_id", "customer_id", "product", "category", "region", "sales_channel"]
    for col in text_cols:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    df["quantity"] = df["quantity"].fillna(0).clip(lower=0)
    for col in ["unit_price", "discount_pct", "revenue", "cost", "profit"]:
        df[col] = df[col].fillna(0)

    # Recalculate profit to keep the KPI internally consistent.
    df["profit"] = df["revenue"] - df["cost"]
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    return df

def save_to_sqlite(df):
    """Persist the cleaned dataset to a local SQLite database."""
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("sales", conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(order_date)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_region ON sales(region)")

def load_from_sqlite():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query("SELECT * FROM sales", conn, parse_dates=["order_date"])

def money(value):
    return f"₹{value:,.0f}"

st.title("📊 End-to-End Business Sales Analytics & BI Dashboard")
st.caption("Python • Pandas • SQLite • Streamlit • Plotly | Sample portfolio project")

with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload a sales CSV", type=["csv"])
    st.caption("Use the included data/sales_data.csv as the starting dataset.")
    st.divider()
    st.header("Dashboard filters")

try:
    raw = load_csv(uploaded.getvalue() if uploaded else None)
    cleaned = clean_data(raw)
    save_to_sqlite(cleaned)
    data = load_from_sqlite()
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.info("Check that your CSV contains the required columns listed in README.md.")
    st.stop()

with st.sidebar:
    min_date = data["order_date"].min().date()
    max_date = data["order_date"].max().date()
    selected_dates = st.date_input(
        "Order date range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date
    )
    regions = sorted(data["region"].dropna().unique().tolist())
    selected_regions = st.multiselect("Region", regions, default=regions)
    categories = sorted(data["category"].dropna().unique().tolist())
    selected_categories = st.multiselect("Category", categories, default=categories)
    channels = sorted(data["sales_channel"].dropna().unique().tolist())
    selected_channels = st.multiselect("Sales channel", channels, default=channels)

if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

filtered = data[
    data["order_date"].dt.date.between(start_date, end_date)
    & data["region"].isin(selected_regions)
    & data["category"].isin(selected_categories)
    & data["sales_channel"].isin(selected_channels)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Change the selections in the sidebar.")
    st.stop()

total_revenue = filtered["revenue"].sum()
total_profit = filtered["profit"].sum()
total_orders = filtered["order_id"].nunique()
total_customers = filtered["customer_id"].nunique()
avg_order_value = total_revenue / total_orders if total_orders else 0
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", money(total_revenue))
k2.metric("Total Profit", money(total_profit))
k3.metric("Orders", f"{total_orders:,}")
k4.metric("Customers", f"{total_customers:,}")
k5.metric("Profit Margin", f"{profit_margin:.1f}%")

st.divider()
left, right = st.columns(2)

with left:
    monthly = (filtered.groupby("order_month", as_index=False)
               .agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
               .sort_values("order_month"))
    fig = px.line(monthly, x="order_month", y=["revenue", "profit"],
                  markers=True, title="Monthly Revenue & Profit",
                  labels={"order_month": "Month", "value": "Amount (₹)", "variable": "Metric"})
    st.plotly_chart(fig, use_container_width=True)

with right:
    region_data = filtered.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    fig = px.bar(region_data, x="region", y="revenue", color="region",
                 title="Revenue by Region", labels={"revenue": "Revenue (₹)", "region": "Region"})
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    category_data = filtered.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    fig = px.pie(category_data, names="category", values="revenue", hole=0.45,
                 title="Revenue Share by Category")
    st.plotly_chart(fig, use_container_width=True)

with right:
    top_products = (filtered.groupby("product", as_index=False)
                    .agg(revenue=("revenue", "sum"), units_sold=("quantity", "sum"))
                    .sort_values("revenue", ascending=False).head(10))
    fig = px.bar(top_products, x="revenue", y="product", orientation="h",
                 title="Top Products by Revenue", color="revenue",
                 labels={"revenue": "Revenue (₹)", "product": "Product"})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Sales performance details")
summary = (filtered.groupby(["region", "category"], as_index=False)
           .agg(orders=("order_id", "nunique"), revenue=("revenue", "sum"),
                profit=("profit", "sum"), units_sold=("quantity", "sum")))
st.dataframe(summary, use_container_width=True, hide_index=True)

st.subheader("Filtered transaction records")
st.caption(f"Showing {len(filtered):,} rows after cleaning and filtering.")
st.dataframe(filtered.drop(columns=["order_month"]), use_container_width=True, hide_index=True)

csv = filtered.drop(columns=["order_month"]).to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered sales data", data=csv,
                   file_name="filtered_sales_data.csv", mime="text/csv")

with st.expander("Data quality report"):
    original_rows = len(raw)
    cleaned_rows = len(cleaned)
    st.write(f"Rows in uploaded/source file: **{original_rows:,}**")
    st.write(f"Rows after cleaning: **{cleaned_rows:,}**")
    st.write(f"Rows removed: **{original_rows-cleaned_rows:,}**")
    st.write(f"Duplicate order IDs remaining: **{cleaned['order_id'].duplicated().sum()}**")
    st.write(f"Missing values remaining: **{int(cleaned.isna().sum().sum())}**")
    st.write(f"Average order value: **{money(avg_order_value)}**")

st.caption("Portfolio demonstration using synthetic sample sales data. Replace it with an authorized real dataset for business use.")
