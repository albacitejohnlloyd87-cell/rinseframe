"""Small helper functions."""

import pandas as pd


def summarize(df):
    """Give a quick data-quality overview of a DataFrame.

    Args:
        df: DataFrame to inspect.

    Returns:
        dict: Row count, column count, total missing values, duplicate rows
        and the number of numeric columns.
    """
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_columns": len(df.select_dtypes(include="number").columns),
    }


def as_column_list(columns):
    """Turn a column selection into a list.

    Args:
        columns: ``None``, one column name, or an iterable of names.

    Returns:
        list or None: ``None`` if no selection was given, else a new list.
    """
    if columns is None:
        return None
    if isinstance(columns, str):
        return [columns]
    return list(columns)
