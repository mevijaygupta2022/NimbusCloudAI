"""Executive dashboard view."""
import pandas as pd
import numpy as np
import streamlit as st


def render():
    st.title("Executive Dashboard")
    st.write("Real-time Quote-to-Cash metrics and business health.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Monthly Recurring Revenue (MRR)", "$124,500", "+8.4%")
    m2.metric("Annual Recurring Revenue (ARR)", "$1.49M", "+12.1%")
    m3.metric("Net Revenue Retention (NRR)", "112%", "+2.1%")
    m4.metric("Customer Churn Rate", "1.2%", "-0.4%")

    st.divider()

    c1, c2 = st.columns([2, 1])
    with c1:
        st.write("#### 📈 MRR Growth (Last 12 Months)")
        months = pd.date_range(start="2025-02-01", periods=12, freq="ME")
        mrr_values = np.linspace(80000, 124500, 12) + np.random.normal(0, 2000, 12)
        chart_data = pd.DataFrame({"MRR ($)": mrr_values}, index=months)
        st.line_chart(chart_data, y="MRR ($)", color="#0052cc")

    with c2:
        st.write("#### 🛒 License Distribution")
        pie_data = pd.DataFrame({
            "Product Family": [
                "Sales Cloud",
                "Service Cloud",
                "Marketing Cloud",
                "Data Cloud",
            ],
            "Licenses": [450, 320, 210, 180],
        })
        st.bar_chart(pie_data.set_index("Product Family"), color="#36B37E")
