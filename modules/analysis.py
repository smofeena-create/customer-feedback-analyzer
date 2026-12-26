from collections import Counter

STOP_WORDS = {
    "the", "is", "in", "to", "of", "and", "a", "for", "on", "with", "at",
    "this", "that", "it", "was", "are", "be", "have", "has", "had", "my",
    "very", "so", "too", "as", "an", "by", "from", "or", "but", "they",
    "their", "i", "we", "you", "me", "our", "your", "not", "no", "just",
}


def get_top_words(text_series, top_n=10):
    words = []
    for text in text_series.dropna():
        for word in str(text).split():
            if len(word) > 2 and word not in STOP_WORDS:
                words.append(word)
    return Counter(words).most_common(top_n)


def generate_insights(df, product_col=None, rating_col=None):
    insights = []
    total = len(df)
    if total == 0:
        return insights

    counts = df["sentiment"].value_counts()
    pos_pct = (counts.get("Positive", 0) / total) * 100
    neg_pct = (counts.get("Negative", 0) / total) * 100

    # 1. Overall mood
    if pos_pct >= 60:
        insights.append(f"Overall sentiment is strong: {pos_pct:.1f}% of feedback is positive.")
    elif neg_pct >= 40:
        insights.append(f"Attention needed: {neg_pct:.1f}% of feedback is negative.")
    else:
        insights.append(
            f"Customer mood is mixed ({pos_pct:.1f}% positive, {neg_pct:.1f}% negative)."
        )

    # 2. Top complaint words (from Negative reviews only)
    neg_df = df[df["sentiment"] == "Negative"]
    top_complaints = get_top_words(neg_df["clean_feedback"], top_n=3)
    if top_complaints:
        complaint_words = ", ".join([word for word, count in top_complaints])
        insights.append(f"Most frequent words in negative reviews: {complaint_words}.")

    # 3. Product with the most negative reviews (if mapped)
    if product_col is not None and not neg_df.empty:
        neg_product_counts = neg_df[product_col].value_counts()
        if not neg_product_counts.empty:
            worst_product = neg_product_counts.idxmax()
            worst_count = int(neg_product_counts.max())
            insights.append(
                f"Product with the most negative feedback: {worst_product} ({worst_count} complaint(s))."
            )

    # 4. Average rating (if mapped)
    if rating_col is not None and not df[rating_col].isna().all():
        avg_rating = df[rating_col].mean()
        insights.append(f"Average customer rating: {avg_rating:.2f}.")

    return insights