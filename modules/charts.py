import pandas as pd
import plotly.express as px

SENTIMENT_COLORS = {
    "Positive": "#22c55e",  # Green
    "Negative": "#ef4444",  # Red
    "Neutral": "#f59e0b",   # Amber / Yellow
}


def sentiment_donut_chart(df):
    counts = df["sentiment"].value_counts().reset_index()
    counts.columns = ["Sentiment", "Count"]

    fig = px.pie(
        counts,
        names="Sentiment",
        values="Count",
        title="Sentiment Distribution",
        hole=0.45,
        color="Sentiment",
        color_discrete_map=SENTIMENT_COLORS,
    )
    return fig


def complaint_words_bar_chart(word_counts, title="Top Complaint Words"):
    if not word_counts:
        return None

    words_df = pd.DataFrame(word_counts, columns=["Word", "Count"])
    words_df = words_df.sort_values("Count", ascending=True)

    fig = px.bar(
        words_df,
        x="Count",
        y="Word",
        orientation="h",
        title=title,
        color_discrete_sequence=["#ef4444"],
    )
    return fig


def product_sentiment_chart(df, product_col):
    if product_col is None:
        return None

    prod_df = df.dropna(subset=[product_col])
    if prod_df.empty:
        return None

    grouped = prod_df.groupby([product_col, "sentiment"]).size().reset_index(name="Count")

    fig = px.bar(
        grouped,
        x=product_col,
        y="Count",
        color="sentiment",
        barmode="group",
        title="Sentiment by Product",
        color_discrete_map=SENTIMENT_COLORS,
    )
    return fig


def sentiment_trend_chart(df, date_col):
    if date_col is None:
        return None

    trend_df = df.dropna(subset=[date_col]).copy()
    if trend_df.empty:
        return None

    trend_df["day"] = trend_df[date_col].dt.date
    daily = trend_df.groupby("day")["sentiment_score"].mean().reset_index()

    fig = px.line(
        daily,
        x="day",
        y="sentiment_score",
        markers=True,
        title="Average Sentiment Score Over Time",
    )
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    return fig