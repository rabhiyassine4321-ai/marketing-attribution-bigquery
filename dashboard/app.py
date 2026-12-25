"""Dashboard: which campaigns really bring revenue?"""
from pathlib import Path

import altair as alt
import duckdb
import streamlit as st

WAREHOUSE = Path(__file__).parents[1] / "warehouse.duckdb"
CHANNEL_NAMES = {"google": "Google Ads", "meta": "Meta Ads", "unattributed": "Unattributed"}

st.set_page_config(page_title="Marketing attribution", layout="wide")
st.title("Which campaigns really bring revenue?")
st.caption("Synthetic data: Google Ads, Meta Ads and HubSpot, July to November 2026")


@st.cache_data
def read_mart(file_version):
    with duckdb.connect(str(WAREHOUSE), read_only=True) as connection:
        data = connection.execute("SELECT * FROM analytics.mart_campaign_performance").df()
    data["campaign"] = data["campaign"].str.replace("_", " ").str.capitalize()
    data["channel"] = data["channel"].map(CHANNEL_NAMES)
    number_columns = ["spend", "clicks", "leads", "new_customers", "revenue"]
    data[number_columns] = data[number_columns].astype(float)
    return data


mart = read_mart(WAREHOUSE.stat().st_mtime)
choice = st.radio("Who gets the credit for a sale?", ["First ad seen", "Last ad seen"], horizontal=True)
selected = mart[mart["attribution_model"] == ("first_touch" if choice == "First ad seen" else "last_touch")]

spend, revenue, customers = (selected[name].sum() for name in ["spend", "revenue", "new_customers"])
paid_revenue = selected.loc[selected["channel"] != "Unattributed", "revenue"].sum()
columns = st.columns(4)
columns[0].metric("Ad spend", f"${spend:,.0f}")
columns[1].metric("Revenue (all deals)", f"${revenue:,.0f}")
columns[2].metric("New customers", f"{customers:,.0f}")
columns[3].metric("Attributed ROAS", f"{paid_revenue / spend:.2f}",
                  help="Revenue linked to a campaign, divided by ad spend")

by_campaign = (selected.groupby(["channel", "campaign"], as_index=False)
               [["spend", "leads", "new_customers", "revenue"]].sum())
paid = by_campaign[by_campaign["spend"] > 0].copy()
paid["cac"] = paid["spend"] / paid["new_customers"].where(paid["new_customers"] > 0)
paid["roas"] = paid["revenue"] / paid["spend"]
paid = paid.sort_values("roas", ascending=False)

left, right = st.columns(2)
colors = alt.Scale(domain=["Google Ads", "Meta Ads"], range=["#1f5fa8", "#d9822b"])
with left:
    st.subheader("Revenue for each $1 of ads (ROAS)")
    bars = alt.Chart(paid).encode(
        x=alt.X("roas:Q", title="ROAS"),
        y=alt.Y("campaign:N", sort=paid["campaign"].tolist(), title=None),
        tooltip=["campaign", "channel", alt.Tooltip("roas:Q", format=".2f")])
    chart = (bars.mark_bar().encode(color=alt.Color("channel:N", scale=colors, title=None,
                                                    legend=alt.Legend(orient="top")))
             + bars.mark_text(align="left", dx=4).encode(text=alt.Text("roas:Q", format=".2f")))
    st.altair_chart(chart.properties(height=320), width="stretch")
with right:
    st.subheader("Spend and revenue by month")
    monthly = (selected.groupby("month", as_index=False)[["spend", "revenue"]].sum()
               .rename(columns={"spend": "Ad spend", "revenue": "Revenue"})
               .melt("month", var_name="measure", value_name="amount"))
    chart = alt.Chart(monthly).mark_line(point=True).encode(
        x=alt.X("yearmonth(month):O", title=None, axis=alt.Axis(format="%b", labelAngle=0)),
        y=alt.Y("amount:Q", title="US dollars", axis=alt.Axis(format="$,.0f")),
        color=alt.Color("measure:N", title=None, legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=["Revenue", "Ad spend"], range=["#2a7d4f", "#6b7280"])),
        tooltip=["measure", alt.Tooltip("amount:Q", format="$,.0f")])
    st.altair_chart(chart.properties(height=320), width="stretch")

st.subheader("Campaign details")
st.dataframe(
    paid.rename(columns={"channel": "Channel", "campaign": "Campaign", "spend": "Spend",
                         "leads": "Leads", "new_customers": "New customers",
                         "revenue": "Revenue", "cac": "CAC", "roas": "ROAS"}),
    hide_index=True, width="stretch",
    column_config={name: st.column_config.NumberColumn(format=number_format) for name, number_format in
                   {"Spend": "$%.0f", "Revenue": "$%.0f", "CAC": "$%.2f", "ROAS": "%.2f",
                    "Leads": "%.0f", "New customers": "%.0f"}.items()})
unattributed = by_campaign.loc[by_campaign["channel"] == "Unattributed", "revenue"].sum()
st.caption(f"${unattributed:,.0f} of revenue has no usable UTM tag. It stays visible as "
           "unattributed instead of being given to a campaign.")
