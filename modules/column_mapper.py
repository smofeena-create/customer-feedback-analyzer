COLUMN_KEYWORDS = {
    "feedback": ["feedback", "comment", "review", "message", "text", "remarks", "opinion"],
    "customer_id": ["customer_id", "cust_id", "user_id", "client_id", "id", "customer"],
    "date": ["date", "timestamp", "time", "created", "day", "month"],
    "product": ["product", "item", "service", "category", "plan", "brand"],
    "rating": ["rating", "score", "stars", "star", "rate"],
}


def guess_column(columns, field_name):
    keywords = COLUMN_KEYWORDS.get(field_name, [])

    # First pass: exact match (best confidence)
    for col in columns:
        clean_col = str(col).strip().lower()
        if clean_col in keywords:
            return col

    # Second pass: partial match (keyword appears inside the column name)
    for col in columns:
        clean_col = str(col).strip().lower()
        for word in keywords:
            if word in clean_col:
                return col

    return None