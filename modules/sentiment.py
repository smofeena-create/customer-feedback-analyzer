from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Create the scorebook analyzer once when the file loads
analyzer = SentimentIntensityAnalyzer()


def get_sentiment_score(text):
    scores = analyzer.polarity_scores(str(text))
    return scores["compound"]


def label_sentiment(score):
    if score >= 0.05:
        return "Positive"
    elif score <= -0.05:
        return "Negative"
    else:
        return "Neutral"


def analyze_sentiment(df, feedback_col):
    result_df = df.copy()
    result_df["sentiment_score"] = result_df[feedback_col].apply(get_sentiment_score)
    result_df["sentiment"] = result_df["sentiment_score"].apply(label_sentiment)
    return result_df