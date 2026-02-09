"""
Retail Data Pipeline — Analytics Dashboard
Connects directly to Snowflake RETAIL_ANALYTICS and visualizes the star schema.

Run: streamlit run app.py
"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()

# ── Page Config ──
st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Snowflake Connection ──
@st.cache_resource
def get_connection():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse="RETAIL_ANALYTICS_WH",
        role=os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
    )

@st.cache_data(ttl=300)
def run_query(query):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query)
    columns = [desc[0] for desc in cursor.description]
    data = cursor.fetchall()
    cursor.close()
    return pd.DataFrame(data, columns=columns)


# ── Sidebar ──
st.sidebar.title("🛒 Retail Analytics")
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Sales Trends", "Product Performance", "Channel Comparison", "Return Analysis", "Inventory Health"],
)
st.sidebar.markdown("---")
st.sidebar.caption("Data Pipeline: FastAPI → ADF → Snowflake → dbt → AI → Dashboard")
st.sidebar.caption("Built with Snowflake, dbt, OpenRouter AI")


# ════════════════════════════════════════
# PAGE: Overview
# ════════════════════════════════════════
if page == "Overview":
    st.title("📊 Retail Performance Overview")
    st.markdown("KPIs across all channels (Jul–Dec 2024)")

    # KPIs
    kpi_data = run_query("""
        SELECT
            COUNT(DISTINCT ORDER_ID) AS total_orders,
            SUM(NET_AMOUNT) AS total_revenue,
            ROUND(AVG(NET_AMOUNT), 2) AS avg_line_value,
            SUM(QUANTITY) AS total_units
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES
    """)

    returns_data = run_query("""
        SELECT COUNT(*) AS total_returns, SUM(REFUND_AMOUNT) AS total_refunds
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_RETURNS_CLASSIFIED
    """)

    customer_data = run_query("""
        SELECT COUNT(*) AS total_customers
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.DIM_CUSTOMER
    """)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("💰 Total Revenue", f"${kpi_data['TOTAL_REVENUE'].iloc[0]:,.0f}")
    col2.metric("🧾 Total Orders", f"{kpi_data['TOTAL_ORDERS'].iloc[0]:,}")
    col3.metric("📦 Units Sold", f"{kpi_data['TOTAL_UNITS'].iloc[0]:,}")
    col4.metric("👥 Customers", f"{customer_data['TOTAL_CUSTOMERS'].iloc[0]:,}")
    col5.metric("↩️ Returns", f"{returns_data['TOTAL_RETURNS'].iloc[0]:,}")

    st.markdown("---")

    # Monthly revenue trend
    monthly = run_query("""
        SELECT
            DATE_TRUNC('month', DATE_KEY) AS MONTH,
            SUM(NET_AMOUNT) AS REVENUE,
            COUNT(DISTINCT ORDER_ID) AS ORDERS
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES
        GROUP BY 1 ORDER BY 1
    """)

    fig = px.area(monthly, x="MONTH", y="REVENUE",
                  title="Monthly Revenue Trend",
                  labels={"REVENUE": "Revenue ($)", "MONTH": ""},
                  color_discrete_sequence=["#2E86AB"])
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Customer segments
    col1, col2 = st.columns(2)
    with col1:
        segments = run_query("""
            SELECT CUSTOMER_SEGMENT, COUNT(*) AS COUNT
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.DIM_CUSTOMER
            GROUP BY 1
        """)
        fig = px.pie(segments, names="CUSTOMER_SEGMENT", values="COUNT",
                     title="Customer Segments",
                     color_discrete_sequence=["#FFD700", "#C0C0C0", "#CD7F32"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        channel = run_query("""
            SELECT CHANNEL, SUM(NET_AMOUNT) AS REVENUE
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES
            GROUP BY 1
        """)
        fig = px.pie(channel, names="CHANNEL", values="REVENUE",
                     title="Revenue by Channel",
                     color_discrete_sequence=["#2E86AB", "#E8563A"])
        st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════
# PAGE: Sales Trends
# ════════════════════════════════════════
elif page == "Sales Trends":
    st.title("📈 Sales Trends")

    # Daily revenue
    daily = run_query("""
        SELECT
            f.DATE_KEY,
            d.DAY_NAME,
            d.IS_WEEKEND,
            SUM(f.NET_AMOUNT) AS REVENUE,
            COUNT(DISTINCT f.ORDER_ID) AS ORDERS
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
        JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_DATE d ON f.DATE_KEY = d.DATE_KEY
        GROUP BY 1, 2, 3 ORDER BY 1
    """)

    fig = px.line(daily, x="DATE_KEY", y="REVENUE",
                  title="Daily Revenue",
                  labels={"REVENUE": "Revenue ($)", "DATE_KEY": ""},
                  color_discrete_sequence=["#2E86AB"])
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        # Revenue by day of week
        dow = run_query("""
            SELECT d.DAY_NAME, d.DAY_OF_WEEK, SUM(f.NET_AMOUNT) AS REVENUE
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
            JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_DATE d ON f.DATE_KEY = d.DATE_KEY
            GROUP BY 1, 2 ORDER BY 2
        """)
        fig = px.bar(dow, x="DAY_NAME", y="REVENUE",
                     title="Revenue by Day of Week",
                     color_discrete_sequence=["#2E86AB"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Revenue by month
        monthly = run_query("""
            SELECT d.MONTH_NAME, d.MONTH, SUM(f.NET_AMOUNT) AS REVENUE
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
            JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_DATE d ON f.DATE_KEY = d.DATE_KEY
            GROUP BY 1, 2 ORDER BY 2
        """)
        fig = px.bar(monthly, x="MONTH_NAME", y="REVENUE",
                     title="Revenue by Month",
                     color_discrete_sequence=["#E8563A"])
        st.plotly_chart(fig, use_container_width=True)

    # Weekend vs Weekday
    weekend = run_query("""
        SELECT
            CASE WHEN d.IS_WEEKEND THEN 'Weekend' ELSE 'Weekday' END AS DAY_TYPE,
            ROUND(AVG(daily_rev.REVENUE), 2) AS AVG_DAILY_REVENUE
        FROM (
            SELECT f.DATE_KEY, SUM(f.NET_AMOUNT) AS REVENUE
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
            GROUP BY 1
        ) daily_rev
        JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_DATE d ON daily_rev.DATE_KEY = d.DATE_KEY
        GROUP BY 1
    """)
    fig = px.bar(weekend, x="DAY_TYPE", y="AVG_DAILY_REVENUE",
                 title="Average Daily Revenue: Weekend vs Weekday",
                 color="DAY_TYPE",
                 color_discrete_sequence=["#2E86AB", "#E8563A"])
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════
# PAGE: Product Performance
# ════════════════════════════════════════
elif page == "Product Performance":
    st.title("🏷️ Product Performance")

    col1, col2 = st.columns(2)

    with col1:
        # Top 10 products by revenue
        top_products = run_query("""
            SELECT p.PRODUCT_NAME, p.CATEGORY, SUM(f.NET_AMOUNT) AS REVENUE
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
            JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_PRODUCT p ON f.SKU = p.SKU
            GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 15
        """)
        fig = px.bar(top_products, x="REVENUE", y="PRODUCT_NAME",
                     orientation='h', color="CATEGORY",
                     title="Top 15 Products by Revenue")
        fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Revenue by category
        cat_rev = run_query("""
            SELECT p.CATEGORY, SUM(f.NET_AMOUNT) AS REVENUE, SUM(f.QUANTITY) AS UNITS
            FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
            JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_PRODUCT p ON f.SKU = p.SKU
            GROUP BY 1 ORDER BY 2 DESC
        """)
        fig = px.bar(cat_rev, x="CATEGORY", y="REVENUE",
                     title="Revenue by Category",
                     color="CATEGORY")
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

    # Product table
    st.subheader("Product Catalog Performance")
    product_table = run_query("""
        SELECT
            p.SKU, p.PRODUCT_NAME, p.CATEGORY,
            p.CURRENT_PRICE, p.TOTAL_UNITS_SOLD,
            ROUND(p.CURRENT_PRICE * p.TOTAL_UNITS_SOLD, 2) AS EST_REVENUE
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.DIM_PRODUCT p
        ORDER BY TOTAL_UNITS_SOLD DESC
    """)
    st.dataframe(product_table, use_container_width=True, height=400)


# ════════════════════════════════════════
# PAGE: Channel Comparison
# ════════════════════════════════════════
elif page == "Channel Comparison":
    st.title("🔀 Channel Comparison: POS vs Online")

    channel_stats = run_query("""
        SELECT
            CHANNEL,
            COUNT(DISTINCT ORDER_ID) AS ORDERS,
            SUM(QUANTITY) AS UNITS,
            SUM(NET_AMOUNT) AS REVENUE,
            ROUND(AVG(NET_AMOUNT), 2) AS AVG_LINE_VALUE
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES
        GROUP BY 1
    """)

    col1, col2 = st.columns(2)
    for _, row in channel_stats.iterrows():
        col = col1 if row["CHANNEL"] == "pos" else col2
        with col:
            st.subheader(f"{'🏪 POS' if row['CHANNEL'] == 'pos' else '🌐 Online'}")
            st.metric("Revenue", f"${row['REVENUE']:,.0f}")
            st.metric("Orders", f"{row['ORDERS']:,}")
            st.metric("Units Sold", f"{row['UNITS']:,}")
            st.metric("Avg Line Value", f"${row['AVG_LINE_VALUE']:.2f}")

    st.markdown("---")

    # Monthly trend by channel
    channel_monthly = run_query("""
        SELECT
            DATE_TRUNC('month', DATE_KEY) AS MONTH,
            CHANNEL,
            SUM(NET_AMOUNT) AS REVENUE
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES
        GROUP BY 1, 2 ORDER BY 1
    """)
    fig = px.line(channel_monthly, x="MONTH", y="REVENUE", color="CHANNEL",
                  title="Monthly Revenue by Channel",
                  color_discrete_sequence=["#2E86AB", "#E8563A"])
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Store performance
    store_perf = run_query("""
        SELECT
            s.STORE_NAME, s.STORE_TYPE,
            SUM(f.NET_AMOUNT) AS REVENUE,
            COUNT(DISTINCT f.ORDER_ID) AS ORDERS
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_SALES f
        JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_STORE s ON f.STORE_ID = s.STORE_ID
        GROUP BY 1, 2 ORDER BY 3 DESC
    """)
    fig = px.bar(store_perf, x="STORE_NAME", y="REVENUE", color="STORE_TYPE",
                 title="Revenue by Store",
                 color_discrete_sequence=["#2E86AB", "#E8563A"])
    st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════
# PAGE: Return Analysis (AI-Classified)
# ════════════════════════════════════════
elif page == "Return Analysis":
    st.title("↩️ Return Analysis (AI-Classified)")
    st.caption("Return reasons classified using Gemini AI via OpenRouter API")

    # Classification stats
    class_stats = run_query("""
        SELECT
            RETURN_REASON_CATEGORY,
            COUNT(*) AS COUNT,
            ROUND(SUM(REFUND_AMOUNT), 2) AS TOTAL_REFUND
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_RETURNS_CLASSIFIED
        WHERE IS_CLASSIFIED = TRUE
        GROUP BY 1 ORDER BY 2 DESC
    """)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(class_stats, names="RETURN_REASON_CATEGORY", values="COUNT",
                     title="Return Reasons Distribution",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(class_stats, x="RETURN_REASON_CATEGORY", y="TOTAL_REFUND",
                     title="Refund Amount by Return Reason",
                     color="RETURN_REASON_CATEGORY",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=450, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # Sample returns with AI classification
    st.subheader("Sample Classified Returns")
    samples = run_query("""
        SELECT
            RETURN_ID, SKU, RETURN_REASON_TEXT,
            RETURN_REASON_CATEGORY, REFUND_AMOUNT
        FROM RETAIL_ANALYTICS.CLEANED_MARTS.FACT_RETURNS_CLASSIFIED
        WHERE IS_CLASSIFIED = TRUE
        ORDER BY DATE_KEY DESC
        LIMIT 20
    """)
    st.dataframe(samples, use_container_width=True, height=400)

    # Return rate by category
    st.subheader("Return Insights")
    total_classified = class_stats["COUNT"].sum()
    for _, row in class_stats.iterrows():
        pct = row["COUNT"] / total_classified * 100
        st.write(f"**{row['RETURN_REASON_CATEGORY']}**: {row['COUNT']} returns ({pct:.1f}%) — ${row['TOTAL_REFUND']:,.2f} in refunds")


# ════════════════════════════════════════
# PAGE: Inventory Health
# ════════════════════════════════════════
elif page == "Inventory Health":
    st.title("📦 Inventory Health")

    # Low stock alerts
    st.subheader("⚠️ Low Stock Alerts (Qty < Reorder Point)")
    alerts = run_query("""
        SELECT
            i.SKU, p.PRODUCT_NAME, p.CATEGORY,
            i.WAREHOUSE_ID,
            i.QUANTITY_ON_HAND_CORRECTED AS CURRENT_STOCK,
            i.REORDER_POINT,
            (i.REORDER_POINT - i.QUANTITY_ON_HAND_CORRECTED) AS SHORTFALL
        FROM RETAIL_STAGING.CLEANED_CLEANED.STG_INVENTORY i
        JOIN RETAIL_ANALYTICS.CLEANED_MARTS.DIM_PRODUCT p ON i.SKU = p.SKU
        WHERE i.QUANTITY_ON_HAND_CORRECTED < i.REORDER_POINT
          AND i.SNAPSHOT_TIMESTAMP = (SELECT MAX(SNAPSHOT_TIMESTAMP) FROM RETAIL_STAGING.CLEANED_CLEANED.STG_INVENTORY)
        ORDER BY SHORTFALL DESC
        LIMIT 20
    """)

    if len(alerts) > 0:
        st.error(f"🚨 {len(alerts)} SKU-warehouse combinations below reorder point!")
        st.dataframe(alerts, use_container_width=True, height=400)
    else:
        st.success("✅ All inventory levels are above reorder points!")

    # Data quality flags
    st.subheader("🔍 Data Quality: Negative Inventory Flags")
    dq = run_query("""
        SELECT COUNT(*) AS FLAGGED_RECORDS,
               ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM RETAIL_STAGING.CLEANED_CLEANED.STG_INVENTORY), 2) AS PCT
        FROM RETAIL_STAGING.CLEANED_CLEANED.STG_INVENTORY
        WHERE IS_DATA_QUALITY_FLAG = TRUE
    """)
    st.metric("Records with Negative Inventory (Corrected)", f"{dq['FLAGGED_RECORDS'].iloc[0]:,} ({dq['PCT'].iloc[0]}%)")

    # Inventory by warehouse
    wh = run_query("""
        SELECT WAREHOUSE_ID,
               SUM(QUANTITY_ON_HAND_CORRECTED) AS TOTAL_STOCK,
               SUM(QUANTITY_RESERVED) AS TOTAL_RESERVED,
               COUNT(DISTINCT SKU) AS SKUS
        FROM RETAIL_STAGING.CLEANED_CLEANED.STG_INVENTORY
        WHERE SNAPSHOT_TIMESTAMP = (SELECT MAX(SNAPSHOT_TIMESTAMP) FROM RETAIL_STAGING.CLEANED_CLEANED.STG_INVENTORY)
        GROUP BY 1
    """)
    fig = px.bar(wh, x="WAREHOUSE_ID", y=["TOTAL_STOCK", "TOTAL_RESERVED"],
                 title="Current Inventory by Warehouse",
                 barmode="group",
                 color_discrete_sequence=["#2E86AB", "#E8563A"])
    st.plotly_chart(fig, use_container_width=True)


# ── Footer ──
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Tech Stack:** FastAPI • Snowflake • dbt • Azure Data Factory • OpenRouter AI • Streamlit"
)
