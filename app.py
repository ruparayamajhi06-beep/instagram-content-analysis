import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Instagram Content Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Instagram Content Performance Dashboard")
st.caption("AI-assisted marketing analytics | Kaggle secondary dataset")

@st.cache_data
def load_data(uploaded_file):
    data = pd.read_csv(uploaded_file)
    data["post_datetime"] = pd.to_datetime(data["post_datetime"], errors="coerce")
    data["total_engagement"] = (
        data["likes"] + data["comments"] + data["shares"] + data["saves"]
    )
    return data

uploaded_file = st.sidebar.file_uploader(
    "Upload Instagram_Analytics.csv",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Upload your Instagram_Analytics.csv file in the sidebar to begin.")
    st.stop()

df = load_data(uploaded_file)

st.sidebar.header("Dashboard Filters")

media_options = sorted(df["media_type"].dropna().unique().tolist())
category_options = sorted(df["content_category"].dropna().unique().tolist())
source_options = sorted(df["traffic_source"].dropna().unique().tolist())

selected_media = st.sidebar.multiselect("Content type", media_options, default=media_options)
selected_categories = st.sidebar.multiselect("Content category", category_options, default=category_options)
selected_sources = st.sidebar.multiselect("Traffic source", source_options, default=source_options)

filtered = df[
    df["media_type"].isin(selected_media)
    & df["content_category"].isin(selected_categories)
    & df["traffic_source"].isin(selected_sources)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Please select at least one option in each filter.")
    st.stop()

# Overview
st.header("1. Performance Overview")
total_posts = len(filtered)
total_impressions = int(filtered["impressions"].sum())
total_reach = int(filtered["reach"].sum())
avg_engagement = filtered["total_engagement"].mean()
avg_rate = filtered["engagement_rate"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Posts", f"{total_posts:,}")
c2.metric("Total Impressions", f"{total_impressions:,}")
c3.metric("Total Reach", f"{total_reach:,}")
c4.metric("Average Engagement / Post", f"{avg_engagement:,.1f}")

c5, c6, c7 = st.columns(3)
c5.metric("Average Engagement Rate", f"{avg_rate:.2f}%")
c6.metric("Total Likes", f"{int(filtered['likes'].sum()):,}")
c7.metric("Followers Gained", f"{int(filtered['followers_gained'].sum()):,}")

st.divider()

# Content type
st.header("2. Content Type Analysis")
media_summary = (
    filtered.groupby("media_type", as_index=False)
    .agg(
        posts=("post_id", "count"),
        avg_engagement=("total_engagement", "mean"),
        avg_impressions=("impressions", "mean"),
        avg_reach=("reach", "mean")
    )
    .round(2)
)
col1, col2 = st.columns(2)
with col1:
    fig = px.bar(
        media_summary, x="media_type", y="avg_engagement",
        color="media_type", title="Average Engagement by Content Type",
        labels={"media_type": "Content Type", "avg_engagement": "Average Engagement"}
    )
    st.plotly_chart(fig, use_container_width=True)
with col2:
    fig = px.bar(
        media_summary, x="media_type", y="avg_impressions",
        color="media_type", title="Average Impressions by Content Type",
        labels={"media_type": "Content Type", "avg_impressions": "Average Impressions"}
    )
    st.plotly_chart(fig, use_container_width=True)
st.dataframe(media_summary, use_container_width=True, hide_index=True)

st.divider()

# Category
st.header("3. Content Category Analysis")
category_summary = (
    filtered.groupby("content_category", as_index=False)
    .agg(
        posts=("post_id", "count"),
        avg_engagement=("total_engagement", "mean"),
        avg_impressions=("impressions", "mean")
    )
    .sort_values("avg_engagement", ascending=False)
    .round(2)
)
fig = px.bar(
    category_summary, x="content_category", y="avg_engagement",
    color="avg_engagement", title="Average Engagement by Content Category",
    labels={"content_category": "Category", "avg_engagement": "Average Engagement"}
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(category_summary, use_container_width=True, hide_index=True)

st.divider()

# Traffic source
st.header("4. Traffic Source Analysis")
traffic_summary = (
    filtered.groupby("traffic_source", as_index=False)
    .agg(
        posts=("post_id", "count"),
        avg_impressions=("impressions", "mean"),
        avg_reach=("reach", "mean"),
        avg_engagement=("total_engagement", "mean")
    )
    .sort_values("avg_impressions", ascending=False)
    .round(2)
)
col1, col2 = st.columns(2)
with col1:
    fig = px.bar(
        traffic_summary, x="traffic_source", y="avg_impressions",
        color="traffic_source", title="Average Impressions by Traffic Source"
    )
    st.plotly_chart(fig, use_container_width=True)
with col2:
    fig = px.bar(
        traffic_summary, x="traffic_source", y="avg_reach",
        color="traffic_source", title="Average Reach by Traffic Source"
    )
    st.plotly_chart(fig, use_container_width=True)
st.dataframe(traffic_summary, use_container_width=True, hide_index=True)

st.divider()

# Posting time
st.header("5. Posting Day and Time Analysis")
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
day_summary = (
    filtered.groupby("day_of_week", as_index=False)
    .agg(posts=("post_id", "count"), avg_engagement=("total_engagement", "mean"))
)
day_summary["day_of_week"] = pd.Categorical(day_summary["day_of_week"], categories=day_order, ordered=True)
day_summary = day_summary.sort_values("day_of_week")

hour_summary = (
    filtered.groupby("post_hour", as_index=False)
    .agg(posts=("post_id", "count"), avg_engagement=("total_engagement", "mean"))
    .sort_values("post_hour")
)

col1, col2 = st.columns(2)
with col1:
    fig = px.bar(
        day_summary, x="day_of_week", y="avg_engagement",
        title="Average Engagement by Day",
        labels={"day_of_week": "Day", "avg_engagement": "Average Engagement"}
    )
    st.plotly_chart(fig, use_container_width=True)
with col2:
    fig = px.line(
        hour_summary, x="post_hour", y="avg_engagement", markers=True,
        title="Average Engagement by Posting Hour",
        labels={"post_hour": "Hour (24-hour format)", "avg_engagement": "Average Engagement"}
    )
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# CTA
st.header("6. Call-to-Action (CTA) Analysis")
cta_summary = (
    filtered.groupby("has_call_to_action", as_index=False)
    .agg(
        posts=("post_id", "count"),
        avg_engagement=("total_engagement", "mean"),
        avg_impressions=("impressions", "mean"),
        avg_followers_gained=("followers_gained", "mean")
    )
    .round(2)
)
cta_summary["CTA"] = cta_summary["has_call_to_action"].map({0: "No CTA", 1: "With CTA"})
fig = px.bar(
    cta_summary, x="CTA", y="avg_engagement", color="CTA",
    title="Average Engagement: With CTA vs Without CTA",
    labels={"avg_engagement": "Average Engagement"}
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(cta_summary[["CTA", "posts", "avg_engagement", "avg_impressions", "avg_followers_gained"]],
             use_container_width=True, hide_index=True)

st.divider()

# Correlation
st.header("7. Relationship Between Performance Metrics")
corr_cols = ["impressions", "total_engagement", "reach", "engagement_rate", "followers_gained"]
corr = filtered[corr_cols].corr().round(2)
fig = px.imshow(
    corr, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r",
    zmin=-1, zmax=1, title="Correlation Heatmap"
)
st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Interpretation note: correlations show associations, not causation. "
    "Dataset source: Kaggle – Instagram Analytics Dataset by Kundan Sagar Bedmutha. "
    "The dataset is secondary data; its representativeness should not be assumed."
)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv,
    file_name="instagram_filtered_data.csv",
    mime="text/csv"
)
