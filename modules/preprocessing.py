import re
import pandas as pd


def clean_text(text):
    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)       # Remove website links
    text = re.sub(r"[^a-z0-9\s']", " ", text)        # Remove symbols/punctuation
    text = re.sub(r"\s+", " ", text).strip()         # Turn extra spaces into one space
    return text


def preprocess_dataframe(df, feedback_col, rating_col=None, date_col=None):
    clean_df = df.copy()
    original_rows = len(clean_df)

    # 1. Remove exact duplicate rows
    clean_df = clean_df.drop_duplicates()
    duplicates_removed = original_rows - len(clean_df)

    # 2. Remove rows where feedback is blank
    before_blank_drop = len(clean_df)
    clean_df = clean_df.dropna(subset=[feedback_col])

    # 3. Clean the feedback text into a NEW column
    clean_df["clean_feedback"] = clean_df[feedback_col].apply(clean_text)

    # 4. Remove rows that became empty after cleaning (e.g., only "!!!" or spaces)
    clean_df = clean_df[clean_df["clean_feedback"] != ""]
    empty_feedback_removed = before_blank_drop - len(clean_df)

    # 5. Safely clean optional Rating and Date columns
    if rating_col is not None:
        clean_df[rating_col] = pd.to_numeric(clean_df[rating_col], errors="coerce")

    if date_col is not None:
        clean_df[date_col] = pd.to_datetime(clean_df[date_col], errors="coerce")

    # 6. Renumber rows cleanly: 0, 1, 2, ...
    clean_df = clean_df.reset_index(drop=True)

    summary = {
        "original_rows": original_rows,
        "duplicates_removed": duplicates_removed,
        "empty_feedback_removed": empty_feedback_removed,
        "final_rows": len(clean_df),
    }
    return clean_df, summary