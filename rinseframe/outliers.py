"""Cleaner that handles outliers using the IQR rule."""

import pandas as pd

from .base import Cleaner
from .utils import as_column_list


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
        """Return ``(lower, upper)`` outlier limits for a numeric Series."""
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        return q1 - self._factor * iqr, q3 + self._factor * iqr

    def find_outliers(self, df):
        """Return a boolean mask of rows that contain an outlier.

        Args:
            df: DataFrame to inspect.

        Returns:
            pandas.Series: ``True`` for rows with at least one outlier.
        """
        mask = pd.Series(False, index=df.index)
        for col in self._numeric_columns(df):
            low, high = self._limits(df[col])
            mask |= (df[col] < low) | (df[col] > high)
        return mask

    def apply(self, df):
        """Drop or clip outliers.

        Args:
            df: DataFrame to clean (not modified in place).

        Returns:
            pandas.DataFrame: Cleaned copy of ``df``.
        """
        result = df.copy()
        mask = self.find_outliers(df)
        if self._method == "drop":
            result = result[~mask]
        else:
            for col in self._numeric_columns(result):
                low, high = self._limits(df[col])
                series = result[col]
                # nullable integers cannot hold a limit that has decimals
                if (pd.api.types.is_extension_array_dtype(series.dtype)
                        and pd.api.types.is_integer_dtype(series.dtype)
                        and ((series < low) | (series > high)).any()):
                    series = series.astype("Float64")
                result[col] = series.clip(low, high)
        self._record(df, result, outlier_rows=int(mask.sum()))
        return result

    def _config(self):
        """Return this cleaner's settings (used by ``==`` and ``repr``)."""
        config = super()._config()
        config.update(columns=self._columns, factor=self._factor,
                      method=self._method)
        return config
