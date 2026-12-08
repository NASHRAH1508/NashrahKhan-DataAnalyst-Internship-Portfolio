
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="ApexPlanet Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Sales Performance & Customer Segmentation")
st.caption("ApexPlanet Data Analytics Internship - Task 3")

# Load data
sales = pd.read_csv(
    "cleaned_sales_data.csv",
    parse_dates=["Order_Date"]
)

rfm = pd.read_csv("customer_rfm_segments.csv")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = sorted(sales["City"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

categories = sorted(
    sales["Category"].dropna().unique()
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

min_date = sales["Order_Date"].min().date()
max_date = sales["Order_Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter data
if len(date_range) == 2:

    start_date, end_date = date_range

    filtered = sales[
        (sales["Order_Date"].dt.date >= start_date) &
        (sales["Order_Date"].dt.date <= end_date) &
        (sales["City"].isin(selected_cities)) &
        (sales["Category"].isin(selected_categories))
    ]

else:
    filtered = sales.iloc[0:0]

if filtered.empty:

    st.warning("No data available for selected filters.")

else:

    # KPIs
    revenue = filtered["Revenue"].sum()
    records = len(filtered)
    customers = filtered["Customer_ID"].nunique()
    avg_sales = revenue / records
    avg_quantity = filtered["Quantity"].mean()

    st.subheader("Business Performance KPIs")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Revenue", f"₹{revenue:,.2f}")
    c2.metric("Sales Records", f"{records:,}")
    c3.metric("Unique Customers", f"{customers:,}")
    c4.metric("Average Sales", f"₹{avg_sales:,.2f}")
    c5.metric("Average Quantity", f"{avg_quantity:.2f}")

    st.divider()

    # Monthly sales
    monthly = (
        filtered.groupby("Year_Month")["Revenue"]
        .sum()
        .reset_index()
    )

    fig1 = px.line(
        monthly,
        x="Year_Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend"
    )

    # Product sales
    product = (
        filtered.groupby("Product")["Revenue"]
        .sum()
        .reset_index()
    )

    fig2 = px.bar(
        product,
        x="Product",
        y="Revenue",
        color="Product",
        title="Revenue by Product"
    )

    left, right = st.columns(2)

    left.plotly_chart(fig1, use_container_width=True)
    right.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # Category sales
    category = (
        filtered.groupby("Category")["Revenue"]
        .sum()
        .reset_index()
    )

    fig3 = px.pie(
        category,
        names="Category",
        values="Revenue",
        title="Category Revenue Distribution",
        hole=0.4
    )

    # City sales
    city = (
        filtered.groupby("City")["Revenue"]
        .sum()
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    fig4 = px.bar(
        city,
        x="City",
        y="Revenue",
        color="City",
        title="Revenue by City"
    )

    left, right = st.columns(2)

    left.plotly_chart(fig3, use_container_width=True)
    right.plotly_chart(fig4, use_container_width=True)

    st.divider()

    # Customer segmentation
    filtered_ids = filtered["Customer_ID"].unique()

    filtered_rfm = rfm[
        rfm["Customer_ID"].isin(filtered_ids)
    ]

    segment_counts = (
        filtered_rfm["Segment"]
        .value_counts()
        .reset_index()
    )

    segment_counts.columns = ["Segment", "Customers"]

    fig5 = px.pie(
        segment_counts,
        names="Segment",
        values="Customers",
        title="Customer Segmentation",
        hole=0.4
    )

    segment_revenue = (
        filtered_rfm.groupby("Segment")["Monetary"]
        .sum()
        .reset_index()
    )

    fig6 = px.bar(
        segment_revenue,
        x="Segment",
        y="Monetary",
        color="Segment",
        title="Segment-wise Revenue"
    )

    left, right = st.columns(2)

    left.plotly_chart(fig5, use_container_width=True)
    right.plotly_chart(fig6, use_container_width=True)

    st.divider()

    st.subheader("Customer RFM Details")

    st.dataframe(
        filtered_rfm.sort_values(
            "Monetary",
            ascending=False
        ),
        use_container_width=True
    )

    st.subheader("Filtered Sales Records")

    st.dataframe(
        filtered,
        use_container_width=True
    )

    st.success("Dashboard loaded successfully!")
