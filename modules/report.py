import io
import pandas as pd
from openpyxl.chart import BarChart, PieChart, Reference

def build_summary_df(df, insights):
    total = len(df)
    counts = df["sentiment"].value_counts()
    pct = (df["sentiment"].value_counts(normalize=True) * 100).round(1)

    rows = [
        {"Metric": "Total Feedback Analyzed", "Value": total},
        {"Metric": "Positive Count", "Value": int(counts.get("Positive", 0))},
        {"Metric": "Positive (%)", "Value": f"{pct.get('Positive', 0.0)}%"},
        {"Metric": "Negative Count", "Value": int(counts.get("Negative", 0))},
        {"Metric": "Negative (%)", "Value": f"{pct.get('Negative', 0.0)}%"},
        {"Metric": "Neutral Count", "Value": int(counts.get("Neutral", 0))},
        {"Metric": "Neutral (%)", "Value": f"{pct.get('Neutral', 0.0)}%"},
    ]

    for number, tip in enumerate(insights, start=1):
        rows.append({"Metric": f"Insight {number}", "Value": tip})

    return pd.DataFrame(rows)


def to_csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")


def to_excel_bytes(analyzed_df, summary_df):
    counts = analyzed_df["sentiment"].value_counts()
    chart_df = pd.DataFrame({
        "Sentiment": ["Positive", "Negative", "Neutral"],
        "Count": [
            int(counts.get("Positive", 0)),
            int(counts.get("Negative", 0)),
            int(counts.get("Neutral", 0)),
        ],
    })

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        chart_df.to_excel(writer, sheet_name="Charts", index=False)
        analyzed_df.to_excel(writer, sheet_name="Detailed Results", index=False)

        # Grab the "Charts" sheet so openpyxl can draw real charts on it
        ws = writer.sheets["Charts"]
        data = Reference(ws, min_col=2, min_row=1, max_row=4)   # B1:B4 (Count)
        cats = Reference(ws, min_col=1, min_row=2, max_row=4)   # A2:A4 (Labels)

        # 1. Bar Chart
        bar = BarChart()
        bar.title = "Feedback Count by Sentiment"
        bar.y_axis.title = "Count"
        bar.x_axis.title = "Sentiment"
        bar.add_data(data, titles_from_data=True)
        bar.set_categories(cats)
        ws.add_chart(bar, "D2")

        # 2. Pie Chart
        pie = PieChart()
        pie.title = "Sentiment Distribution"
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(cats)
        ws.add_chart(pie, "D19")

    return output.getvalue()