def validate_dataframe(df):
    report = {
        "is_empty": df.empty,
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
    }
    return report