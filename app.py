import streamlit as st
import pandas as pd
from modules.validation import validate_dataframe
from modules.column_mapper import guess_column
from modules.preprocessing import preprocess_dataframe
from modules.sentiment import analyze_sentiment
from modules.analysis import get_top_words, generate_insights
from modules.charts import (
    sentiment_donut_chart,
    complaint_words_bar_chart,
    product_sentiment_chart,
    sentiment_trend_chart,
)
from modules.report import build_summary_df, to_csv_bytes, to_excel_bytes

st.set_page_config(
    page_title="Customer Feedback Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Customer Feedback Analyzer")
st.subheader("Manager Dashboard")
st.write(
    "Upload a customer feedback file (CSV or Excel) to analyze sentiment, "
    "uncover key issues, and download an executive summary report."
)

st.divider()
@st.cache_data
def load_data(file):
    file_name = file.name.lower()
    if file_name.endswith(".csv"):
        try:
            return pd.read_csv(file)
        except UnicodeDecodeError:
            file.seek(0)
            return pd.read_csv(file, encoding="latin-1")
    elif file_name.endswith(".xlsx"):
        return pd.read_excel(file, engine="openpyxl")
    return None
# --- File Upload Section ---
st.header("1. Upload Customer Feedback File")

uploaded_file = st.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:
    if uploaded_file.size == 0:
        st.error("The uploaded file is completely empty (0 bytes). Please upload a valid file.")
        st.stop()

    try:
        df = load_data(uploaded_file)
    except pd.errors.EmptyDataError:
        st.error("This file has no columns or data inside. Please check your file.")
        st.stop()
    except Exception as error:
        st.error(f"Could not read this file. Reason: {error}")
        st.stop()

    report = validate_dataframe(df)

    if report["is_empty"]:
        st.error("The file has column headers, but no feedback rows inside.")
        st.stop()

    st.success(f"Loaded **{uploaded_file.name}** successfully!")
    st.write(f"Rows: **{df.shape[0]}** | Columns: **{df.shape[1]}**")

    if report["missing_values"] > 0:
        st.warning(f"Found **{report['missing_values']}** missing cell(s). We'll handle them during cleaning.")

    if report["duplicate_rows"] > 0:
        st.warning(f"Found **{report['duplicate_rows']}** duplicate row(s). Please double-check your dataset.")

    st.dataframe(df.head())
# --- Column Mapping Section ---
    st.divider()
    st.header("2. Map Your Columns")
    st.write("We guessed the best match for each column. Please confirm or change them below.")

    columns = list(df.columns)
    optional_choices = ["None"] + columns

    def get_index(options, guessed_col):
        if guessed_col in options:
            return options.index(guessed_col)
        return 0

    col1, col2 = st.columns(2)

    with col1:
        feedback_col = st.selectbox(
            "Feedback Text Column (Required) *",
            options=columns,
            index=get_index(columns, guess_column(columns, "feedback")),
        )
        customer_id_col = st.selectbox(
            "Customer ID Column (Optional)",
            options=optional_choices,
            index=get_index(optional_choices, guess_column(columns, "customer_id")),
        )
        date_col = st.selectbox(
            "Date Column (Optional)",
            options=optional_choices,
            index=get_index(optional_choices, guess_column(columns, "date")),
        )

    with col2:
        product_col = st.selectbox(
            "Product / Service Column (Optional)",
            options=optional_choices,
            index=get_index(optional_choices, guess_column(columns, "product")),
        )
        rating_col = st.selectbox(
            "Rating Column (Optional)",
            options=optional_choices,
            index=get_index(optional_choices, guess_column(columns, "rating")),
        )

    column_mapping = {
        "feedback": feedback_col,
        "customer_id": None if customer_id_col == "None" else customer_id_col,
        "date": None if date_col == "None" else date_col,
        "product": None if product_col == "None" else product_col,
        "rating": None if rating_col == "None" else rating_col,
    }

    if df[feedback_col].isna().all():
        st.error(f"The selected feedback column **'{feedback_col}'** is completely empty! Please pick another column.")
        st.stop()

    st.info(f"Selected feedback column: **{feedback_col}**")
        # --- Data Cleaning Section ---
    st.divider()
    st.header("3. Clean & Prepare Data")

    clean_df, clean_summary = preprocess_dataframe(
        df,
        feedback_col=feedback_col,
        rating_col=column_mapping["rating"],
        date_col=column_mapping["date"],
    )

    if clean_df.empty:
        st.error("No usable feedback rows remained after cleaning. Please check your file.")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Original Rows", clean_summary["original_rows"])
    c2.metric("Duplicates Removed", clean_summary["duplicates_removed"])
    c3.metric("Empty Feedback Removed", clean_summary["empty_feedback_removed"])
    c4.metric("Clean Rows Ready", clean_summary["final_rows"])

    st.write("**Preview (Original vs. Cleaned Feedback):**")
    st.dataframe(clean_df[[feedback_col, "clean_feedback"]].head())
        # --- Sentiment Analysis Section ---
    st.divider()
    st.header("4. Sentiment Analysis")

    analyzed_df = analyze_sentiment(clean_df, feedback_col)

    sentiment_counts = analyzed_df["sentiment"].value_counts()
    sentiment_pct = (analyzed_df["sentiment"].value_counts(normalize=True) * 100).round(1)

    total = len(analyzed_df)
    pos_count = int(sentiment_counts.get("Positive", 0))
    neg_count = int(sentiment_counts.get("Negative", 0))
    neu_count = int(sentiment_counts.get("Neutral", 0))

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Total Analyzed", total)
    s2.metric("Positive", f"{pos_count} ({sentiment_pct.get('Positive', 0.0)}%)")
    s3.metric("Negative", f"{neg_count} ({sentiment_pct.get('Negative', 0.0)}%)")
    s4.metric("Neutral", f"{neu_count} ({sentiment_pct.get('Neutral', 0.0)}%)")

    st.dataframe(analyzed_df[[feedback_col, "sentiment_score", "sentiment"]].head(10))
    # --- Analysis & Insights Section ---
    st.divider()
    st.header("5. Key Insights & Common Issues")

    insights = generate_insights(
        analyzed_df,
        product_col=column_mapping["product"],
        rating_col=column_mapping["rating"],
    )

    for tip in insights:
        st.write(f"- {tip}")

    w1, w2 = st.columns(2)

    with w1:
        st.subheader("Top Words (All Feedback)")
        top_words = get_top_words(analyzed_df["clean_feedback"], top_n=10)
        if top_words:
            top_words_df = pd.DataFrame(top_words, columns=["Word", "Count"])
            st.dataframe(top_words_df)
        else:
            st.info("Not enough words to display.")

    with w2:
        st.subheader("Common Complaint Words (Negative Only)")
        neg_feedback = analyzed_df[analyzed_df["sentiment"] == "Negative"]["clean_feedback"]
        complaint_words = get_top_words(neg_feedback, top_n=10)
        if complaint_words:
            complaint_df = pd.DataFrame(complaint_words, columns=["Word", "Count"])
            st.dataframe(complaint_df)
        else:
            st.success("No negative reviews found!")
        # --- Visualizations Section ---
    st.divider()
    st.header("6. Visual Dashboard")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.plotly_chart(sentiment_donut_chart(analyzed_df))

    with chart_col2:
        complaint_fig = complaint_words_bar_chart(complaint_words)
        if complaint_fig is not None:
            st.plotly_chart(complaint_fig)
        else:
            st.info("No negative complaint words to chart.")

    prod_fig = product_sentiment_chart(analyzed_df, column_mapping["product"])
    trend_fig = sentiment_trend_chart(analyzed_df, column_mapping["date"])

    if prod_fig is not None or trend_fig is not None:
        chart_col3, chart_col4 = st.columns(2)
        with chart_col3:
            if prod_fig is not None:
                st.plotly_chart(prod_fig)
        with chart_col4:
            if trend_fig is not None:
                st.plotly_chart(trend_fig)
    # --- Download Report Section ---
    st.divider()
    st.header("7. Download Analysis Report")
    st.write("Export your analyzed feedback and summary insights to share with your team.")

    summary_df = build_summary_df(analyzed_df, insights)
    csv_bytes = to_csv_bytes(analyzed_df)
    excel_bytes = to_excel_bytes(analyzed_df, summary_df)

    d1, d2 = st.columns(2)

    with d1:
        st.download_button(
            label="Download CSV Report",
            data=csv_bytes,
            file_name="feedback_analysis_report.csv",
            mime="text/csv",
        )

    with d2:
        st.download_button(
            label="Download Excel Report (Summary + Details)",
            data=excel_bytes,
            file_name="feedback_analysis_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )