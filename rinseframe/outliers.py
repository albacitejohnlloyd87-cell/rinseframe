"""Cleaner that handles outliers using the IQR rule."""

import pandas as pd

from .base import Cleaner
from .utils import (as_column_list, is_missing, present_values, quantile)


class OutlierCleaner(Cleaner):
    """Detect outliers with the IQR rule and drop or clip them.

    A value is an outlier if it is below ``Q1 - factor * IQR`` or above
    ``Q3 + factor * IQR``.

    Args:
        columns: Numeric columns to check. ``None`` means all numeric columns,
            including numeric IDs, so list the columns if you have any.
            Text and True/False columns are skipped.
        factor: IQR multiplier (1.5 is the common default).
        method: ``"drop"`` removes outlier rows, ``"clip"`` caps the values
            at the limits.
        priority: Execution order inside a pipeline. The default (15) runs
            outlier handling after duplicates but before missing values are
            filled, so outliers cannot distort the fill value.
    """

    def __init__(self, columns=None, factor=1.5, method="drop", priority=15):
        """Create the cleaner and validate ``method`` and ``factor``."""
        super().__init__(priority=priority)
        if method not in ("drop", "clip"):
            raise ValueError("method must be 'drop' or 'clip'")
        if factor <= 0:
            raise ValueError("factor must be positive")
        self._columns = as_column_list(columns)
        self._factor = factor
        self._method = method

    @property
    def factor(self):
        """float: The IQR multiplier."""
        return self._factor

    def _numeric_columns(self, df):
        """Return the numeric columns this cleaner should check."""
        cols = self._columns if self._columns is not None else list(df.columns)
        return [c for c in cols
                if pd.api.types.is_numeric_dtype(df[c])
                and not pd.api.types.is_bool_dtype(df[c])]

    def _limits(self, series):
        """Return ``(lower, upper)`` limits, or ``None`` if there is no data."""
        values = present_values(series.tolist())
        if not values:
            return None
        q1, q3 = quantile(values, 0.25), quantile(values, 0.75)
        iqr = q3 - q1
        return q1 - self._factor * iqr, q3 + self._factor * iqr

    def find_outliers(self, df):
        """Return a boolean mask of rows that contain an outlier.

        Args:
            df: DataFrame to inspect.

        Returns:
            pandas.Series: ``True`` for rows with at least one outlier.

        Time complexity: O(k * n log n) for n rows and k numeric columns.
        """
        flags = [False] * len(df)
        for col in self._numeric_columns(df):
            limits = self._limits(df[col])
            if limits is None:
                continue
            low, high = limits
            for pos, value in enumerate(df[col].tolist()):
                if not is_missing(value) and (value < low or value > high):
                    flags[pos] = True
        return pd.Series(flags, index=df.index, dtype=bool)

    def _clip(self, series):
        """Return ``series`` with outliers capped at the limits."""
        limits = self._limits(series)
        if limits is None:
            return series
        low, high = limits
        clipped = []
        changed = False
        for value in series.tolist():
            if not is_missing(value) and value < low:
                value, changed = low, True
            elif not is_missing(value) and value > high:
                value, changed = high, True
            clipped.append(value)
        if not changed:
            return series
        dtype = series.dtype
        if pd.api.types.is_integer_dtype(dtype):  # limits can have decimals
            dtype = ("Float64" if pd.api.types.is_extension_array_dtype(dtype)
                     else "float64")
        return pd.Series(clipped, index=series.index, dtype=dtype,
                         name=series.name)

    def apply(self, df):
        """Drop or clip outliers.

        Args:
            df: DataFrame to clean (not modified in place).

        Returns:
            pandas.DataFrame: Cleaned copy of ``df``.
        """
        result = df.copy()
        mask = self.find_outliers(df)
        outlier_rows = 0
        for flag in mask.tolist():
            outlier_rows += flag
        if self._method == "drop":
            result = result[~mask]
        else:
            for col in self._numeric_columns(result):
                result[col] = self._clip(result[col])
        self._record(df, result, outlier_rows=outlier_rows)
        return result

    def _config(self):
        """Return this cleaner's settings (used by ``==`` and ``repr``)."""
        config = super()._config()
        config.update(columns=self._columns, factor=self._factor,
                      method=self._method)
        return config
