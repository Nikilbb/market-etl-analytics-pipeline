import pandas as pd
import requests
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Market Analytics & ETL Hub", page_icon="📊", layout="wide"
)

st.title("📊 Automated Market Data & Analytics Hub")
st.caption(
    "Live ETL Ingestion, Relational Persistence & Automated Analytics Engine"
)

# Sidebar: Pipeline Controls
st.sidebar.header("⚙️ Data Pipeline Control")
if st.sidebar.button("🔄 Trigger ETL Sync", use_container_width=True):
  try:
    res = requests.post(f"{API_BASE_URL}/pipeline/trigger-sync")
    if res.status_code == 200:
      st.sidebar.success("ETL Pipeline sync triggered in background!")
    else:
      st.sidebar.error("Failed to trigger pipeline.")
  except Exception as e:
    st.sidebar.error(f"Could not connect to API: {e}")

st.sidebar.divider()
st.sidebar.markdown("""
**Pipeline Specs:**
- **Source:** External REST API
- **Transformer:** Pandas Vectorized Aggregations
- **Storage:** SQLite via SQLAlchemy ORM
- **API Engine:** FastAPI
""")

# Fetch Analytical Summaries from FastAPI Backend
try:
  summary_res = requests.get(f"{API_BASE_URL}/analytics/summary")
  category_res = requests.get(f"{API_BASE_URL}/analytics/by-category")

  if summary_res.status_code == 200 and category_res.status_code == 200:
    summary_data = summary_res.json()
    category_data = category_res.json()

    # Top Metric Cards
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(
        "Total Tracked Products", summary_data.get("total_products", 0), "Items"
    )
    m2.metric(
        "Average Price", f"€{summary_data.get('average_price_eur', 0.0)}"
    )
    m3.metric("Average Rating", f"⭐ {summary_data.get('average_rating', 0.0)}")
    m4.metric(
        "Inventory In-Stock", f"{summary_data.get('in_stock_rate_pct', 0.0)}%"
    )

    st.divider()

    # Category Visualizations
    col_left, col_right = st.columns([3, 2])

    df_cat = pd.DataFrame(category_data)

    if not df_cat.empty:
      with col_left:
        st.subheader("📦 Inventory by Category")
        st.bar_chart(
            data=df_cat,
            x="category",
            y="product_count",
            color="#2b7bba",
            height=350,
        )

      with col_right:
        st.subheader("💶 Average Price by Category (€)")
        st.bar_chart(
            data=df_cat,
            x="category",
            y="avg_price_eur",
            color="#27ae60",
            height=350,
        )

      # Data Table
      st.subheader("📋 Category Breakdown Metrics")
      st.dataframe(
          df_cat.rename(
              columns={
                  "category": "Category",
                  "product_count": "Product Count",
                  "avg_price_eur": "Avg Price (€)",
                  "avg_rating": "Avg Rating",
                  "total_stock": "Total Inventory Units",
              }
          ),
          use_container_width=True,
          hide_index=True,
      )
    else:
      st.info(
          "No category data available. Please trigger the ETL pipeline in the"
          " sidebar."
      )

  else:
    st.error("API returned an error while fetching metrics.")

except Exception as err:
  st.warning(
      "⚠️ FastAPI backend is not reachable. Ensure `uvicorn main:app --reload`"
      " is running."
  )