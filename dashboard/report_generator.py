from io import BytesIO
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


def generate_executive_report(filtered_df):

    # Load datasets
    data_path = Path(__file__).resolve().parent.parent / "data" / "processed"

    retail = filtered_df.copy()

    customers = pd.read_csv(
        data_path / "customer_segments.csv"
    )

    selected_customer_ids = retail["CustomerID"].dropna().unique()

    customers = customers[
        customers["CustomerID"].isin(selected_customer_ids)
    ].copy()

    customer_revenue = retail.groupby("CustomerID")["Revenue"].sum()

    customers["Monetary"] = (
        customers["CustomerID"].map(customer_revenue)
    )

    anomaly_data = pd.read_csv(
        data_path / "order_anomaly_data.csv",
        dtype={"InvoiceNo": str}
    )

    selected_invoices = retail["InvoiceNo"].astype(str).unique()

    anomaly_data = anomaly_data[
        anomaly_data["InvoiceNo"].isin(selected_invoices)
    ].copy()

    invoice_revenue = retail.groupby(
        retail["InvoiceNo"].astype(str)
    )["Revenue"].sum()

    anomaly_data["Total_Revenue"] = (
        anomaly_data["InvoiceNo"].map(invoice_revenue)
    )

    anomalies = anomaly_data.groupby("Status").agg(
        Total_Orders=("InvoiceNo", "count"),
        Average_Quantity=("Total_Quantity", "mean"),
        Average_Revenue=("Total_Revenue", "mean"),
        Total_Revenue=("Total_Revenue", "sum"),
        Average_Products=("Unique_Products", "mean")
    ).reset_index()

    models = pd.read_csv(
        data_path / "final_model_comparison.csv"
    )

    rules = pd.read_csv(
        data_path / "product_association_rules.csv"
    )

    # Calculate business metrics
    revenue = retail["Revenue"].sum()
    orders = retail["InvoiceNo"].nunique()
    total_customers = retail["CustomerID"].nunique()
    products = retail["StockCode"].nunique()

    avg_order = revenue / orders if orders else 0

    country_revenue = retail.groupby(
        "Country"
    )["Revenue"].sum().sort_values(ascending=False)

    if not country_revenue.empty and revenue > 0:
        leading_country = country_revenue.index[0]
        market_share = country_revenue.iloc[0] / revenue * 100
    else:
        leading_country = "No Data"
        market_share = 0.0

    high_value = customers[
        customers["Segment"] == "High-Value Loyal Customers"
    ]

    flagged = anomalies[
        anomalies["Status"] == "Anomaly"
    ]

    flagged_orders = flagged["Total_Orders"].sum()
    flagged_revenue = flagged["Total_Revenue"].sum()

    total_anomaly_orders = anomalies["Total_Orders"].sum()

    anomaly_rate = (
        flagged_orders / total_anomaly_orders * 100
        if total_anomaly_orders > 0
        else 0.0
    )

    best_model = models.sort_values("MAE").iloc[0]

    best_rule = rules.sort_values(
        "lift", ascending=False
    ).iloc[0]

    # Create PDF in memory
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = colors.HexColor("#6366F1")
    styles["Heading2"].textColor = colors.HexColor("#312E81")

    elements = []

    # Report header
    elements.append(
        Paragraph("RetailIQ", styles["Title"])
    )

    elements.append(
        Paragraph(
            "Executive Business Intelligence Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"Generated: {datetime.now():%d %B %Y, %H:%M}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    # Reusable table function
    def add_table(title, rows):

        elements.append(
            Paragraph(title, styles["Heading2"])
        )

        table = Table(
            [["Metric", "Value"]] + rows,
            colWidths=[260, 235],
            repeatRows=1
        )

        table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#111827")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold"),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.HexColor("#F1F5F9"), colors.white]),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),

            ("TOPPADDING", (0, 0), (-1, -1), 10),

            ("GRID", (0, 0), (-1, -1),
             0.4, colors.HexColor("#CBD5E1"))

        ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

    # Executive summary
    add_table("1. Executive Summary", [

        ["Total Revenue", f"£{revenue:,.2f}"],
        ["Total Orders", f"{orders:,}"],
        ["Total Customers", f"{total_customers:,}"],
        ["Total Products", f"{products:,}"],
        ["Average Order Value", f"£{avg_order:,.2f}"]

    ])

    # Customer intelligence
    add_table("2. Customer Intelligence", [

        ["High-Value Customers", f"{len(high_value):,}"],

        ["High-Value Segment Revenue",
         f"£{high_value['Monetary'].sum():,.2f}"],

        ["Leading Market", str(leading_country)],

        ["Leading Market Revenue Share",
         f"{market_share:.2f}%"]

    ])

    # Risk monitoring
    add_table("3. AI Risk Monitoring", [

        ["Flagged Transactions", f"{flagged_orders:,}"],

        ["Anomaly Rate", f"{anomaly_rate:.2f}%"],

        ["Flagged Revenue", f"£{flagged_revenue:,.2f}"]

    ])

    # Forecasting performance
    add_table("4. AI Forecasting Performance (Global Dataset)", [

        ["Best Model by MAE", str(best_model["Model"])],

        ["Mean Absolute Error",
         f"£{best_model['MAE']:,.2f}"],

        ["RMSE", f"£{best_model['RMSE']:,.2f}"],

        ["R-Squared", f"{best_model['R2']:.4f}"],

        ["Baseline Improvement",
         f"{best_model['Improvement_Percentage']:.2f}%"]

    ])

    # Strategic recommendations
    elements.append(
        Paragraph(
            "5. Strategic Business Recommendations",
            styles["Heading2"]
        )
    )

    # Market recommendation
    if country_revenue.empty:
        market_advice = (
            "No transactions match the selected filters."
        )

    elif len(country_revenue) == 1:
        market_advice = (
            f"{escape(str(leading_country))} represents "
            "the only market in the selected data. "
            "Remove country filters to evaluate market diversification."
        )

    elif market_share > 70:
        market_advice = (
            f"{escape(str(leading_country))} generates "
            f"{market_share:.2f}% of selected revenue. "
            "Evaluate opportunities to diversify markets."
        )

    else:
        market_advice = (
            "Continue monitoring geographic revenue distribution."
        )

    recommendations = [

        f"<b>Market Expansion:</b> {market_advice}",

        f"<b>Customer Retention:</b> "
        f"Prioritize retention campaigns for "
        f"{len(high_value):,} high-value customers "
        "in the selected data after validating "
        "their purchase activity.",

        (
            f"<b>Risk Management:</b> Review "
            f"{flagged_orders:,} flagged transactions "
            "before taking financial action."
            if flagged_orders > 0
            else "<b>Risk Management:</b> No transactions "
                 "were flagged in the selected data."
        ),

        f"<b>Forecasting (Global Dataset):</b> "
        f"Evaluate the {escape(str(best_model['Model']))} "
        "model for future business planning. "
        "Model performance is based on global historical data.",

        f"<b>Cross-Selling (Global Dataset):</b> "
        f"Test product bundles combining "
        f"{escape(str(best_rule['antecedents']))} and "
        f"{escape(str(best_rule['consequents']))}. "
        f"Association lift: {best_rule['lift']:.2f}. "
        "Validate relevance to the selected market."

    ]

    for recommendation in recommendations:

        elements.append(
            Paragraph(recommendation, styles["Normal"])
        )

        elements.append(Spacer(1, 12))

    elements.append(
        Paragraph(
            "Note: Flagged transactions are potential anomalies, "
            "not confirmed fraud. Forecasts and recommendations "
            "require business validation.",
            styles["Normal"]
        )
    )

    # Build PDF
    doc.build(elements)

    buffer.seek(0)

    return buffer.getvalue()