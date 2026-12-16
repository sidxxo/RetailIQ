import numpy as np
import joblib
import plotly.graph_objects as go
import streamlit as st
import pandas as pd
import plotly.express as px
from report_generator import generate_executive_report
from pathlib import Path

st.set_page_config(
    page_title="RetailIQ",
    page_icon="📊",
    layout="wide"
)



st.markdown("""
<style>

/* Main dashboard spacing */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
}

/* Premium KPI cards */
div[data-testid="stMetric"] {
    background-color: #111827;
    border: 1px solid #263449;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}

div[data-testid="stMetric"]:hover {
    border-color: #6366F1;
}

div[data-testid="stMetricLabel"] {
    color: #94A3B8;
    font-size: 14px;
}

div[data-testid="stMetricValue"] {
    color: #F1F5F9;
    font-size: 28px;
    font-weight: 700;
}

/* Dashboard headings */
h1 {
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2, h3 {
    font-weight: 600 !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #6366F1;
    font-weight: 600;
}

/* Charts */
div[data-testid="stPlotlyChart"] {
    background-color: #111827;
    border: 1px solid #263449;
    border-radius: 16px;
    padding: 0;
    overflow: hidden;
    box-sizing: border-box;
}

/* Premium sidebar */
section[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263449;
    min-width: 300px;
    max-width: 300px;
}

/* Navigation spacing */
section[data-testid="stSidebar"]
div[role="radiogroup"] {
    gap: 4px;
}

/* Navigation items */
section[data-testid="stSidebar"]
div[role="radiogroup"] label {
    padding: 9px 10px;
    border-radius: 8px;
    min-height: 42px;
    transition: all 0.2s ease;
    cursor: pointer;
}

/* Navigation text */
section[data-testid="stSidebar"]
div[role="radiogroup"] label p {
    font-size: 14px;
    line-height: 1.4;
}

/* Hover effect */
section[data-testid="stSidebar"]
div[role="radiogroup"] label:hover {
    background-color: #1E293B;
}

/* Selected navigation */
section[data-testid="stSidebar"]
div[role="radiogroup"] label:has(input:checked) {
    background-color: #292B53;
    border-left: 3px solid #6366F1;
}

section[data-testid="stSidebar"]
div[role="radiogroup"] label:has(input:checked) p {
    color: #C7D2FE;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"


@st.cache_data
def load_data():
    df = pd.read_csv(
        DATA_DIR / "cleaned_retail.csv.gz",
        dtype={"InvoiceNo": str},
        low_memory=False
    )

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    return df


df = load_data()


# Premium Sidebar Branding

with st.sidebar:
    st.html("""
<div style="padding: 10px 0 20px 0;">
<div style="font-size: 32px; font-weight: 800; letter-spacing: -1px; color: #F1F5F9;">
Retail<span style="color: #818CF8;">IQ</span>
</div>
<div style="font-size: 11px; color: #94A3B8; margin-top: 5px;">
AI BUSINESS INTELLIGENCE
</div>
</div>
""")


st.sidebar.divider()



page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Executive Overview",
        "Sales Analytics",
        "Customer Intelligence",
        "Sales Forecasting",
        "Product Recommendations",
        "Anomaly Detection",
        "Model Performance"
    ],
    format_func=lambda name: {
        "Executive Overview": "📊 Executive Overview",
        "Sales Analytics": "📈 Sales Analytics",
        "Customer Intelligence": "👥 Customer Intelligence",
        "Sales Forecasting": "🔮 Sales Forecasting",
        "Product Recommendations": "🛒 Product Recommendations",
        "Anomaly Detection": "🛡️ Anomaly Detection",
        "Model Performance": "🧠 Model Performance"
    }.get(name, name)
)









# Interactive Dashboard Filters

with st.sidebar.expander("Dashboard Filters", expanded=False):

    min_date = df["InvoiceDate"].min().date()
    max_date = df["InvoiceDate"].max().date()

    selected_dates = st.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    countries = sorted(df["Country"].dropna().unique())

    selected_countries = st.multiselect(
        "Select Countries",
        options=countries,
        default=[]
    )

    products = sorted(df["Description"].dropna().unique())

    selected_products = st.multiselect(
        "Select Products",
        options=products,
        default=[]
    )

# Apply Filters

filtered_df = df.copy()

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = filtered_df[
        (filtered_df["InvoiceDate"].dt.date >= start_date)
        & (filtered_df["InvoiceDate"].dt.date <= end_date)
    ]

if selected_countries:

    filtered_df = filtered_df[
        filtered_df["Country"].isin(selected_countries)
    ]

if selected_products:

    filtered_df = filtered_df[
        filtered_df["Description"].isin(selected_products)
    ]


# Invalidate PDF when dashboard filters change

current_filter_signature = (
    tuple(selected_dates),
    tuple(sorted(selected_countries)),
    tuple(sorted(selected_products))
)

if st.session_state.get("report_filter_signature") != current_filter_signature:

    st.session_state.pop("executive_pdf", None)

    st.session_state["report_filter_signature"] = current_filter_signature















# Sidebar Navigation



if page == "Executive Overview":

    st.title("Executive Overview")
    st.caption("AI-powered retail business intelligence")

    if st.button("Generate Executive Report"):

        with st.spinner("Generating executive report..."):

            st.session_state["executive_pdf"] = (
                generate_executive_report(filtered_df)
            )

    if "executive_pdf" in st.session_state:

        st.download_button(
            label="Download Executive PDF Report",
            data=st.session_state["executive_pdf"],
            file_name="RetailIQ_Executive_Report.pdf",
            mime="application/pdf",
            width="stretch"
        )
        
        
    if filtered_df.empty:
        st.warning(
            "No transactions found for the selected filters. "
            "Please adjust your filters."
        )
        st.stop()

    total_revenue = filtered_df["Revenue"].sum()
    total_orders = filtered_df["InvoiceNo"].nunique()
    total_customers = filtered_df["CustomerID"].nunique()
    total_products = filtered_df["StockCode"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Revenue", f"£{total_revenue:,.2f}")
    c2.metric("Total Orders", f"{total_orders:,}")
    c3.metric("Total Customers", f"{total_customers:,}")
    c4.metric("Total Products", f"{total_products:,}")

    st.divider()
    
    
    
    
        # Automated Executive Business Insights

    st.subheader("Executive Business Insights")

    st.caption(
        "Automatically generated insights from retail data"
    )

    avg_order_value = (
        total_revenue / total_orders
        if total_orders else 0
    )

    revenue_per_customer = (
        total_revenue / total_customers
        if total_customers else 0
    )

    orders_per_customer = (
        total_orders / total_customers
        if total_customers else 0
    )

    country_revenue = (
        df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    product_revenue = (
        df.groupby("Description")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Order Value",
        f"£{avg_order_value:,.2f}"
    )

    col2.metric(
        "Revenue per Customer",
        f"£{revenue_per_customer:,.2f}"
    )

    col3.metric(
        "Orders per Customer",
        f"{orders_per_customer:.2f}"
    )

    # Business Insights

    with st.container(border=True):

        st.markdown("### 💡 Key Business Insights")

        if not country_revenue.empty and total_revenue > 0:

            top_country = country_revenue.index[0]

            country_share = (
                country_revenue.iloc[0]
                / total_revenue * 100
            )

            st.markdown(
                f"🌍 **Leading Market:** {top_country} "
                f"generates {country_share:.2f}% "
                "of total revenue."
            )

        if not product_revenue.empty:

            top_product = product_revenue.index[0]

            st.markdown(
                f"🏆 **Top Revenue Product:** "
                f"{top_product}."
            )

        st.markdown(
            f"🛒 **Order Value:** The average order "
            f"generates £{avg_order_value:,.2f}."
        )

        st.markdown(
            f"👥 **Customer Activity:** There are "
            f"{orders_per_customer:.2f} orders per "
            "recorded unique customer overall."
        )

    st.divider()


        # AI Risk Monitoring

    st.subheader("AI Risk Monitoring")

    st.caption(
        "Machine learning powered transaction monitoring"
    )

    anomaly_path = DATA_DIR / "order_anomaly_data.csv"

    if anomaly_path.exists():

        risk_df = pd.read_csv(anomaly_path)

        flagged_orders = risk_df[
            risk_df["Status"] == "Anomaly"
        ]

        flagged_count = len(flagged_orders)

        risk_rate = (
            flagged_count / len(risk_df) * 100
            if len(risk_df) else 0
        )

        flagged_revenue = (
            flagged_orders["Total_Revenue"].sum()
        )

        r1, r2, r3 = st.columns(3)

        r1.metric(
            "Flagged Transactions",
            f"{flagged_count:,}"
        )

        r2.metric(
            "Anomaly Rate",
            f"{risk_rate:.2f}%"
        )

        r3.metric(
            "Flagged Revenue",
            f"£{flagged_revenue:,.2f}"
        )

        if flagged_count > 0:

            st.warning(
                f"⚠️ {flagged_count:,} unusual transactions "
                "have been identified. Further investigation "
                "is recommended."
            )

        else:

            st.info(
                "No unusual transactions were flagged."
            )

    else:

        st.info("Anomaly detection data is unavailable.")

    st.divider()
    
    
    
        # Executive AI Forecasting Insights

    st.subheader("AI Forecasting Intelligence")

    st.caption(
        "Predictive analytics and forecasting model performance"
    )

    performance_path = (
        DATA_DIR / "final_model_comparison.csv"
    )

    if performance_path.exists():

        executive_models = pd.read_csv(
            performance_path
        )

        executive_models = executive_models.sort_values(
            "MAE"
        )

        if not executive_models.empty:

            executive_best = executive_models.iloc[0]

            f1, f2, f3, f4 = st.columns(4)

            f1.metric(
                "Best AI Model",
                executive_best["Model"]
            )

            f2.metric(
                "Forecast MAE",
                f"£{executive_best['MAE']:,.2f}"
            )

            f3.metric(
                "R² Score",
                f"{executive_best['R2']:.2f}"
            )

            f4.metric(
                "Baseline Improvement",
                f"{executive_best['Improvement_Percentage']:.2f}%"
            )

            st.info(
                f"{executive_best['Model']} achieved "
                "the lowest MAE among the evaluated "
                "forecasting models."
            )

        else:

            st.info("No model results available.")

    else:

        st.info("Model performance data unavailable.")

    st.divider()
    
    
    
    
    
       
    # Dynamic Business Recommendation Engine

    from pathlib import Path

    recommendation_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "processed"
    )

    retail_rec = pd.read_csv(
        recommendation_path / "cleaned_retail.csv.gz",
        dtype={"InvoiceNo": str},
        low_memory=False
    )

    customer_rec = pd.read_csv(
        recommendation_path / "customer_segments.csv"
    )

    anomaly_rec = pd.read_csv(
        recommendation_path / "anomaly_summary.csv"
    )

    model_rec = pd.read_csv(
        recommendation_path / "final_model_comparison.csv"
    )

    rules_rec = pd.read_csv(
        recommendation_path / "product_association_rules.csv"
    )

    st.subheader("Strategic Business Recommendations")

    st.caption(
        "Dynamic recommendations powered by retail analytics "
        "and machine learning results"
    )

    # 1. Market Expansion

    country_revenue = (
        retail_rec.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    leading_country = country_revenue.index[0]

    market_share = (
        country_revenue.iloc[0]
        / country_revenue.sum()
    ) * 100

    with st.container(border=True):

        st.markdown("### 🌍 Market Expansion")

        st.metric(
            "Leading Market Revenue Share",
            f"{market_share:.2f}%"
        )

        st.write(
            f"{leading_country} generates "
            f"{market_share:.2f}% of total revenue."
        )

        if market_share > 70:
            st.warning(
                "High geographic revenue concentration. "
                "Explore opportunities in international markets."
            )
        else:
            st.info(
                "Continue monitoring geographic revenue distribution."
            )

    # 2. Customer Retention

    loyal_customers = customer_rec[
        customer_rec["Segment"] == "High-Value Loyal Customers"
    ]

    loyal_count = len(loyal_customers)

    loyal_revenue = loyal_customers["Monetary"].sum()

    with st.container(border=True):

        st.markdown("### 👥 Customer Retention")

        col1, col2 = st.columns(2)

        col1.metric(
            "High-Value Customers",
            f"{loyal_count:,}"
        )

        col2.metric(
            "Segment Revenue",
            f"£{loyal_revenue:,.2f}"
        )

        st.write(
            f"Prioritize retention campaigns for the "
            f"{loyal_count:,} customers classified "
            "in the high-value segment."
        )

        st.caption(
            "Validate customer recency and frequency "
            "before targeting loyalty offers."
        )

    # 3. Risk Management

    flagged = anomaly_rec[
        anomaly_rec["Status"] == "Anomaly"
    ]

    flagged_orders = flagged["Total_Orders"].sum()

    flagged_revenue = flagged["Total_Revenue"].sum()

    anomaly_rate = (
        flagged_orders
        / anomaly_rec["Total_Orders"].sum()
    ) * 100

    with st.container(border=True):

        st.markdown("### 🛡️ Risk Management")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Flagged Orders",
            f"{flagged_orders:,}"
        )

        col2.metric(
            "Anomaly Rate",
            f"{anomaly_rate:.2f}%"
        )

        col3.metric(
            "Flagged Revenue",
            f"£{flagged_revenue:,.2f}"
        )

        if flagged_orders > 0:
            st.warning(
                f"Review {flagged_orders:,} unusual orders "
                "through manual investigation."
            )
        else:
            st.success("No orders were flagged.")

        st.caption(
            "Anomalies are not confirmed fraud or financial losses."
        )

    # 4. Forecasting Strategy

    best_forecast = model_rec.sort_values("MAE").iloc[0]

    selected_model = best_forecast["Model"]

    improvement = best_forecast["Improvement_Percentage"]

    with st.container(border=True):

        st.markdown("### 🔮 Forecasting Strategy")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Best Model",
            selected_model
        )

        col2.metric(
            "Forecast MAE",
            f"£{best_forecast['MAE']:,.2f}"
        )

        col3.metric(
            "Baseline Improvement",
            f"{improvement:.2f}%"
        )

        if improvement > 0:
            st.success(
                f"{selected_model} reduced reported MAE "
                f"by {improvement:.2f}% against the seasonal baseline."
            )
        else:
            st.info(
                "No improvement over the seasonal baseline was found."
            )

        st.caption(
            "Validate identical test dates and forecasting horizons "
            "before using the model for business planning."
        )

    # 5. Cross-Selling Opportunities

    qualified_rules = rules_rec[
        (rules_rec["confidence"] >= 0.60)
        & (rules_rec["lift"] > 1)
        & (rules_rec["support"] >= 0.01)
    ]

    with st.container(border=True):

        st.markdown("### 🛒 Cross-Selling Opportunities")

        if not qualified_rules.empty:

            best_rule = qualified_rules.sort_values(
                ["lift", "confidence"],
                ascending=False
            ).iloc[0]

            product_a = best_rule["antecedents"]

            product_b = best_rule["consequents"]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Confidence",
                f"{best_rule['confidence'] * 100:.2f}%"
            )

            col2.metric(
                "Lift",
                f"{best_rule['lift']:.2f}x"
            )

            col3.metric(
                "Support",
                f"{best_rule['support'] * 100:.2f}%"
            )

            st.markdown("**Recommended Product Combination**")

            st.write(f"Product A: {product_a}")

            st.write(f"Product B: {product_b}")

            st.info(
                "Test these products as a promotional bundle "
                "or cross-selling recommendation."
            )

        else:
            st.info(
                "No association rules meet the selected thresholds."
            )

    st.divider()

    
    
    
    
    
    
    
    daily_sales = (
        filtered_df.groupby(
            filtered_df["InvoiceDate"].dt.normalize()
        )["Revenue"]
        .sum()
        .reset_index()
        .sort_values("InvoiceDate")
    )
    

    fig = px.line(
        daily_sales,
        x="InvoiceDate",
        y="Revenue",
        title="Daily Revenue Trend",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        config={"displaylogo": False}
    )

    col1, col2 = st.columns(2)

    country_sales = (
        filtered_df.groupby("Country")["Revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig_country = px.bar(
        country_sales,
        x="Revenue",
        y="Country",
        orientation="h",
        title="Top 10 Countries by Revenue",
        template="plotly_dark"
    )

    col1.plotly_chart(
        fig_country,
        width="stretch"
    )

    top_products = (
        filtered_df.groupby("Description")["Revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig_products = px.bar(
        top_products,
        x="Revenue",
        y="Description",
        orientation="h",
        title="Top 10 Products by Revenue",
        template="plotly_dark"
    )

    col2.plotly_chart(
        fig_products,
        width="stretch"
    )


elif page == "Sales Analytics":

    st.title("Sales Analytics")
    st.caption("Explore retail business performance")

    # Filters
    col1, col2 = st.columns(2)

    date_range = col1.date_input(
        "Select Date Range",
        value=(
            df["InvoiceDate"].min().date(),
            df["InvoiceDate"].max().date()
        )
    )

    countries = col2.multiselect(
        "Select Countries",
        options=sorted(df["Country"].dropna().unique())
    )

    filtered_df = df.copy()

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = filtered_df[
            (filtered_df["InvoiceDate"].dt.date >= start_date) &
            (filtered_df["InvoiceDate"].dt.date <= end_date)
        ]

    if countries:

        filtered_df = filtered_df[
            filtered_df["Country"].isin(countries)
        ]

    if filtered_df.empty:
        st.warning("No sales found for the selected filters.")
        st.stop()

    # Business KPIs
    revenue = filtered_df["Revenue"].sum()

    orders = filtered_df["InvoiceNo"].nunique()

    customers = filtered_df["CustomerID"].nunique()

    avg_order = revenue / orders if orders else 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Revenue", f"£{revenue:,.2f}")

    c2.metric("Orders", f"{orders:,}")

    c3.metric("Customers", f"{customers:,}")

    c4.metric("Average Order Value", f"£{avg_order:,.2f}")

    st.divider()

    # Monthly Revenue
    monthly_sales = (
        filtered_df
        .set_index("InvoiceDate")["Revenue"]
        .resample("MS")
        .sum()
        .reset_index()
    )

    fig = px.area(
        monthly_sales,
        x="InvoiceDate",
        y="Revenue",
        title="Monthly Revenue Trend",
        template="plotly_dark"
    )

    st.plotly_chart(
    fig,
    width="stretch",
    config={
        "displayModeBar": False,
        "displaylogo": False
    }
)
    # Top Products
    top_products = (
        filtered_df.groupby("Description")["Quantity"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig_products = px.bar(
        top_products,
        x="Quantity",
        y="Description",
        orientation="h",
        title="Top 10 Best-Selling Products",
        template="plotly_dark"
    )

    fig_products.update_yaxes(autorange="reversed")

    st.plotly_chart(
        fig_products,
        width="stretch"
    )

    # Country-wise Revenue
    country_sales = (
        filtered_df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    fig_country = px.choropleth(
        country_sales,
        locations="Country",
        locationmode="country names",
        color="Revenue",
        color_continuous_scale="Blues",
        title="Global Sales Distribution",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig_country,
        width="stretch"
    )

    # Transaction Table
    st.subheader("Sales Transactions")

    st.dataframe(
        filtered_df.head(1000),
        width="stretch"
    )

    # Download Report
    st.download_button(
        label="Download Sales Report",
        data=filtered_df.to_csv(index=False),
        file_name="retailiq_sales_report.csv",
        mime="text/csv"
    )


elif page == "Customer Intelligence":

    st.title("Customer Intelligence")
    st.caption("AI-powered customer segmentation and RFM analysis")

    customers = pd.read_csv(
        DATA_DIR / "customer_segments.csv"
    )

    if "Segment" not in customers.columns:
        customers["Segment"] = customers["Cluster"].apply(
            lambda x: f"Cluster {x}"
        )

    # Customer KPIs

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Customers",
        f"{customers['CustomerID'].nunique():,}"
    )

    c2.metric(
        "Customer Segments",
        customers["Segment"].nunique()
    )

    c3.metric(
        "Average Customer Spending",
        f"£{customers['Monetary'].mean():,.2f}"
    )

    c4.metric(
        "Average Purchase Frequency",
        f"{customers['Frequency'].mean():.2f}"
    )

    st.divider()

    # Customer Segment Summary

    segment_summary = customers.groupby("Segment").agg(

        Total_Customers=("CustomerID", "nunique"),

        Total_Revenue=("Monetary", "sum"),

        Average_Recency=("Recency", "mean"),

        Average_Frequency=("Frequency", "mean"),

        Average_Monetary=("Monetary", "mean")

    ).reset_index()

    col1, col2 = st.columns(2)

    # Customer Distribution

    fig_segments = px.pie(

        segment_summary,

        names="Segment",

        values="Total_Customers",

        hole=0.5,

        title="Customer Segment Distribution",

        template="plotly_dark"

    )

    col1.plotly_chart(
        fig_segments,
        width="stretch"
    )

    # Revenue by Segment

    fig_revenue = px.bar(

        segment_summary,

        x="Segment",

        y="Total_Revenue",

        color="Segment",

        title="Revenue by Customer Segment",

        template="plotly_dark"

    )

    col2.plotly_chart(
        fig_revenue,
        width="stretch"
    )

    # RFM Customer Visualisation

    st.subheader("Customer Behaviour Analysis")

    fig_rfm = px.scatter(

        customers,

        x="Frequency",

        y="Monetary",

        color="Segment",

        hover_data=["CustomerID", "Recency"],

        log_x=True,

        log_y=True,

        title="Customer Spending vs Purchase Frequency",

        template="plotly_dark"

    )

    st.plotly_chart(
        fig_rfm,
        width="stretch"
    )

    # Segment Summary

    st.subheader("Customer Segment Summary")

    st.dataframe(
        segment_summary.round(2),
        width="stretch"
    )

    # Customer Filter

    st.subheader("Explore Customers")

    selected_segments = st.multiselect(

        "Select Customer Segments",

        options=customers["Segment"].unique(),

        default=customers["Segment"].unique().tolist()

    )

    filtered_customers = customers[
        customers["Segment"].isin(selected_segments)
    ]

    st.dataframe(
        filtered_customers,
        width="stretch"
    )

    # Download Customer Report

    st.download_button(

        label="Download Customer Report",

        data=filtered_customers.to_csv(index=False),

        file_name="retailiq_customer_report.csv",

        mime="text/csv"

    )


elif page == "Sales Forecasting":

    st.title("AI Sales Forecasting")

    st.caption(
        "Predict future retail revenue using Machine Learning"
    )

    # Load trained model

    model = joblib.load(
        MODEL_DIR / "random_forest_sales.pkl"
    )

    features = joblib.load(
        MODEL_DIR / "sales_features.pkl"
    )

    # Load historical sales

    daily = pd.read_csv(
        DATA_DIR / "daily_sales.csv"
    )

    daily["Date"] = pd.to_datetime(daily["Date"])

    daily = daily.sort_values("Date")

    daily = (
        daily.set_index("Date")["Revenue"]
        .asfreq("D", fill_value=0)
        .reset_index()
    )

    # Model KPIs

    c1, c2, c3 = st.columns(3)

    c1.metric("Best Model", "Random Forest")

    c2.metric("MAE", "£11,704.47")

    c3.metric("R² Score", "0.60")

    st.divider()

    # Historical Revenue

    fig = px.line(
        daily,
        x="Date",
        y="Revenue",
        title="Historical Daily Revenue",
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # Forecasting interface

    st.subheader("Predict Future Sales")

    forecast_days = st.slider(
        "Select Forecast Period",
        min_value=1,
        max_value=30,
        value=7
    )

    if st.button("Generate AI Forecast"):

        history = daily["Revenue"].tolist()

        last_date = daily["Date"].max()

        predictions = []

        for i in range(forecast_days):

            next_date = last_date + pd.Timedelta(
                days=i + 1
            )

            feature_data = {

                "Day": next_date.day,

                "Month": next_date.month,

                "DayOfWeek": next_date.dayofweek,

                "Quarter": next_date.quarter,

                "IsWeekend": int(
                    next_date.dayofweek >= 5
                ),

                "Lag_1": history[-1],

                "Lag_7": history[-7],

                "Lag_14": history[-14],

                "Lag_30": history[-30],

                "Rolling_7": np.mean(history[-7:]),

                "Rolling_14": np.mean(history[-14:]),

                "Rolling_30": np.mean(history[-30:])

            }

            input_df = pd.DataFrame([feature_data])

            input_df = input_df[list(features)]

            prediction = float(
                model.predict(input_df)[0]
            )

            prediction = max(0, prediction)

            history.append(prediction)

            predictions.append({

                "Date": next_date,

                "Predicted_Revenue": prediction

            })

        forecast_df = pd.DataFrame(predictions)

        # Forecast KPIs

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Forecast Revenue",
            f"£{forecast_df['Predicted_Revenue'].sum():,.2f}"
        )

        c2.metric(
            "Average Daily Revenue",
            f"£{forecast_df['Predicted_Revenue'].mean():,.2f}"
        )

        c3.metric(
            "Highest Predicted Revenue",
            f"£{forecast_df['Predicted_Revenue'].max():,.2f}"
        )

        # Forecast Chart

        fig = go.Figure()

        recent = daily.tail(60)

        fig.add_trace(
            go.Scatter(
                x=recent["Date"],
                y=recent["Revenue"],
                name="Historical Sales",
                mode="lines"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=forecast_df["Date"],
                y=forecast_df["Predicted_Revenue"],
                name="Predicted Sales",
                mode="lines+markers",
                line=dict(
                    color="#00CC96",
                    dash="dash"
                )
            )
        )

        fig.update_layout(
            title="AI Future Sales Forecast",
            template="plotly_dark",
            xaxis_title="Date",
            yaxis_title="Revenue (£)"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.subheader("Forecast Report")

        st.dataframe(
            forecast_df.round(2),
            width="stretch"
        )

        st.download_button(
            "Download Forecast Report",
            data=forecast_df.to_csv(index=False),
            file_name="retailiq_forecast.csv",
            mime="text/csv"
        )


elif page == "Product Recommendations":

    st.title("AI Product Recommendations")

    st.caption(
        "Market Basket Analysis and intelligent cross-selling"
    )

    # Load association rules

    rules = joblib.load(
        MODEL_DIR / "association_rules.pkl"
    )

    # Business KPIs

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Association Rules",
        len(rules)
    )

    c2.metric(
        "Average Confidence",
        f"{rules['confidence'].mean() * 100:.2f}%"
    )

    c3.metric(
        "Highest Lift",
        f"{rules['lift'].max():.2f}x"
    )

    st.divider()

    # Extract available products

    products = sorted({
        product
        for items in rules["antecedents"]
        for product in items
    })

    st.subheader("Product Recommendation Engine")

    selected_product = st.selectbox(
        "Select a Product",
        options=products
    )

    min_confidence = st.slider(
        "Minimum Confidence",
        min_value=0.0,
        max_value=1.0,
        value=0.3,
        step=0.05
    )

    # Find recommendations

    recommendations = rules[
        rules["antecedents"].apply(
            lambda items: items == frozenset(
                [selected_product]
            )
        )
    ].copy()

    recommendations = recommendations[
        recommendations["confidence"] >= min_confidence
    ]

    recommendations = recommendations.sort_values(
        "lift",
        ascending=False
    ).head(10)

    if recommendations.empty:

        st.warning(
            "No recommendations found. Try another product "
            "or reduce the minimum confidence."
        )

    else:

        recommendations["Recommended Product"] = (
            recommendations["consequents"].apply(
                lambda items: ", ".join(sorted(items))
            )
        )

        recommendations["Confidence (%)"] = (
            recommendations["confidence"] * 100
        )

        recommendations["Support (%)"] = (
            recommendations["support"] * 100
        )

        st.success(
            f"Found {len(recommendations)} recommendations"
        )

        # Recommendation table

        display_columns = [

            "Recommended Product",

            "Confidence (%)",

            "Support (%)",

            "lift"

        ]

        st.dataframe(
            recommendations[display_columns].round(2),
            width="stretch"
        )

        # Recommendation chart

        fig = px.bar(

            recommendations,

            x="Confidence (%)",

            y="Recommended Product",

            color="lift",

            orientation="h",

            title="Recommended Products by Confidence",

            color_continuous_scale="Viridis",

            template="plotly_dark"

        )

        fig.update_yaxes(
            autorange="reversed"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.download_button(

            "Download Recommendations",

            data=recommendations[
                display_columns
            ].to_csv(index=False),

            file_name="product_recommendations.csv",

            mime="text/csv"

        )

    st.divider()

    # Market Basket Analysis

    st.subheader("Market Basket Analysis")

    fig_rules = px.scatter(

        rules,

        x="support",

        y="confidence",

        color="lift",

        title="Association Rules Analysis",

        template="plotly_dark",

        color_continuous_scale="Viridis"

    )

    st.plotly_chart(
        fig_rules,
        width="stretch"
    )

    # Strongest product combinations

    st.subheader("Top 10 Product Associations")

    top_rules = rules.nlargest(
        10,
        "lift"
    ).copy()

    top_rules["antecedents"] = (
        top_rules["antecedents"].apply(
            lambda items: ", ".join(sorted(items))
        )
    )

    top_rules["consequents"] = (
        top_rules["consequents"].apply(
            lambda items: ", ".join(sorted(items))
        )
    )

    st.dataframe(

        top_rules[
            [
                "antecedents",
                "consequents",
                "support",
                "confidence",
                "lift"
            ]
        ].round(4),

        width="stretch"

    )


elif page == "Anomaly Detection":

    st.title("AI Anomaly Detection")

    st.caption(
        "Identify unusual retail transactions using Machine Learning"
    )

    anomaly_df = pd.read_csv(
        DATA_DIR / "order_anomaly_data.csv"
    )

    anomaly_df["InvoiceDate"] = pd.to_datetime(
        anomaly_df["InvoiceDate"]
    )

    anomalous = anomaly_df[
        anomaly_df["Status"] == "Anomaly"
    ]

    total_orders = len(anomaly_df)
    anomaly_count = len(anomalous)

    anomaly_percentage = (
        anomaly_count / total_orders
    ) * 100

    anomaly_revenue = anomalous["Total_Revenue"].sum()

    # KPI Cards

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col2.metric(
        "Anomalous Orders",
        f"{anomaly_count:,}"
    )

    col3.metric(
        "Anomaly Rate",
        f"{anomaly_percentage:.2f}%"
    )

    col4.metric(
        "Anomalous Revenue",
        f"£{anomaly_revenue:,.2f}"
    )

    st.divider()

    # Transaction Distribution

    st.subheader("Transaction Anomaly Analysis")

    fig = px.scatter(
        anomaly_df,
        x="Total_Quantity",
        y="Total_Revenue",
        color="Status",
        hover_data=[
            "InvoiceNo",
            "Unique_Products",
            "Anomaly_Score"
        ],
        color_discrete_map={
            "Normal": "#636EFA",
            "Anomaly": "#EF553B"
        },
        title="Normal vs Anomalous Transactions"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # Order Distribution

    col1, col2 = st.columns(2)

    with col1:

        status_counts = (
            anomaly_df["Status"]
            .value_counts()
            .reset_index()
        )

        status_counts.columns = ["Status", "Count"]

        fig = px.pie(
            status_counts,
            names="Status",
            values="Count",
            hole=0.5,
            title="Transaction Distribution"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with col2:

        fig = px.histogram(
            anomaly_df,
            x="Anomaly_Score",
            color="Status",
            nbins=50,
            title="Anomaly Score Distribution"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.divider()

    # Transaction Investigation

    st.subheader("Investigate Unusual Transactions")

    min_revenue = st.number_input(
        "Minimum Order Revenue (£)",
        min_value=0,
        value=0,
        step=100
    )

    filtered_anomalies = anomalous[
        anomalous["Total_Revenue"] >= min_revenue
    ].sort_values(
        "Total_Revenue",
        ascending=False
    )

    st.dataframe(
        filtered_anomalies,
        width="stretch"
    )

    st.download_button(
        label="Download Anomaly Report",
        data=filtered_anomalies.to_csv(index=False),
        file_name="anomaly_report.csv",
        mime="text/csv"
    )

    st.info(
        "Anomalous transactions require further investigation. "
        "They are not necessarily fraudulent."
    )
    
elif page == "Model Performance":

    st.title("AI Model Performance")

    st.caption(
        "Machine Learning and Deep Learning "
        "forecasting model evaluation"
    )

    model_results = pd.read_csv(
        DATA_DIR / "final_model_comparison.csv"
    )

    model_results = model_results.sort_values(
        "MAE"
    ).reset_index(drop=True)

    best_model = model_results.iloc[0]

    # KPI Cards

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Best Model",
        best_model["Model"]
    )

    col2.metric(
        "Best MAE",
        f"£{best_model['MAE']:,.2f}"
    )

    col3.metric(
        "Best R² Score",
        f"{best_model['R2']:.2f}"
    )

    col4.metric(
        "Baseline Improvement",
        f"{best_model['Improvement_Percentage']:.2f}%"
    )

    st.divider()

    # Model Categories

    model_categories = {
        "Seasonal Baseline": "Baseline",
        "Random Forest": "Machine Learning",
        "XGBoost": "Machine Learning",
        "LSTM V1": "Deep Learning",
        "LSTM V2": "Deep Learning",
        "GRU": "Deep Learning",
        "ANN": "Deep Learning"
    }

    model_results["Category"] = (
        model_results["Model"].map(model_categories)
    )

    # MAE Comparison

    st.subheader("Forecasting Model Comparison")

    fig = px.bar(
        model_results,
        x="Model",
        y="MAE",
        color="Category",
        text_auto=".2s",
        title="Mean Absolute Error Comparison",
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    fig.update_layout(
        xaxis_title="Forecasting Model",
        yaxis_title="MAE (£)"
    )

    st.plotly_chart(fig, width="stretch")

    st.caption(
        "Lower MAE indicates better forecasting performance."
    )

    # RMSE and R2 Comparison

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            model_results,
            x="Model",
            y="RMSE",
            color="Category",
            title="RMSE Comparison",
            text_auto=".2s"
        )

        st.plotly_chart(fig, width="stretch")

    with col2:

        fig = px.bar(
            model_results,
            x="Model",
            y="R2",
            color="Category",
            title="R² Score Comparison",
            text_auto=".2f"
        )

        fig.add_hline(y=0)

        st.plotly_chart(fig, width="stretch")

    st.divider()

    # Baseline Improvement

    st.subheader("Improvement Over Seasonal Baseline")

    fig = px.bar(
        model_results,
        x="Model",
        y="Improvement_Percentage",
        color="Improvement_Percentage",
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
        text_auto=".2f",
        title="MAE Improvement Percentage"
    )

    fig.add_hline(y=0)

    fig.update_layout(
        yaxis_title="Improvement (%)"
    )

    st.plotly_chart(fig, width="stretch")

    # Interactive Leaderboard

    st.divider()

    st.subheader("Model Performance Leaderboard")

    selected_metric = st.selectbox(
        "Rank Models By",
        ["MAE", "RMSE", "R2", "Improvement_Percentage"]
    )

    ascending = selected_metric in ["MAE", "RMSE"]

    leaderboard = model_results.sort_values(
        selected_metric,
        ascending=ascending
    ).reset_index(drop=True)

    leaderboard.index = leaderboard.index + 1

    st.dataframe(
        leaderboard.round(2),
        width="stretch"
    )

    # Model Selection

    st.divider()

    st.subheader("Final Model Selection")

    st.success(
        f"{best_model['Model']} achieved the lowest "
        "MAE among the evaluated models."
    )

    st.markdown("""
    ### Why Random Forest?

    - Lowest Mean Absolute Error.
    - Lowest Root Mean Squared Error.
    - Highest R² score.
    - Improved performance over the seasonal baseline.
    - Better reported results than the tested deep learning models.
    """)

    st.info(
        "Deep learning models may require more historical "
        "data and additional feature engineering to achieve "
        "better forecasting performance."
    )

    st.warning(
        "A fair model comparison requires identical test dates "
        "and forecasting horizons for all models."
    )

    # Download Performance Report

    st.download_button(
        label="Download Model Performance Report",
        data=model_results.to_csv(index=False),
        file_name="retailiq_model_performance.csv",
        mime="text/csv"
    )