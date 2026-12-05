"""Outlier detection and handling using the IQR method."""

import math

import pandas as pd

from .base import Cleaner


class OutlierCleaner(Cleaner):
    """Detect and handle numerical outliers using the IQR rule.

    Args:
        columns: Columns to clean. None selects all numeric columns.
        factor: Positive IQR multiplier.
        method: Either "drop" or "clip".
        priority: Execution order inside a pipeline.
    """

    def __init__(
        self,
        columns=None,
        factor=1.5,
        method="drop",
        priority=30,
    ):
        """Initialize the outlier cleaner."""
        super().__init__(priority=priority)

        if method not in ("drop", "clip"):
            raise ValueError("method must be 'drop' or 'clip'")

        self._columns = (
            list(columns) if columns is not None else None
        )
        self._method = method
        self.factor = factor

    @property
    def factor(self):
        """Return the IQR multiplier."""
        return self._factor

    @factor.setter
    def factor(self, value):
        """Set a positive and finite IQR multiplier."""
        if isinstance(value, bool) or not isinstance(
            value, (int, float)
        ):
            raise TypeError("factor must be a number")

        if not math.isfinite(value) or value <= 0:
            raise ValueError("factor must be positive and finite")

        self._factor = float(value)

    def _get_columns(self, df):
        """Return the numeric columns selected for cleaning."""
        if not isinstance(df, pd.DataFrame):
            raise TypeError("df must be a pandas DataFrame")

        numeric = df.select_dtypes(include="number").columns

        if self._columns is None:
            return list(numeric)

        for column in self._columns:
            if column not in df.columns:
                raise ValueError(f"Column not found: {column}")

            if column not in numeric:
                raise ValueError(f"Column is not numeric: {column}")

        return self._columns

    def _bounds(self, series):
        """Calculate the lower and upper IQR boundaries."""
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - self._factor * iqr
        upper = q3 + self._factor * iqr

        return lower, upper

    def find_outliers(self, df):
        """Return rows containing outliers in selected columns."""
        columns = self._get_columns(df)
        mask = pd.Series(False, index=df.index)

        for column in columns:
            lower, upper = self._bounds(df[column])

            detected = (
                (df[column] < lower)
                | (df[column] > upper)
            )

            mask = mask | detected.fillna(False)

        return df.loc[mask].copy()

    def apply(self, df):
        """Return a cleaned copy of the DataFrame."""
        columns = self._get_columns(df)
        result = df.copy()
        outliers = self.find_outliers(df)

        if self._method == "drop":
            mask = pd.Series(False, index=df.index)

            for column in columns:
                lower, upper = self._bounds(df[column])

                detected = (
                    (df[column] < lower)
                    | (df[column] > upper)
                )

                mask = mask | detected.fillna(False)

            result = result.loc[~mask].copy()

        else:
            for column in columns:
                lower, upper = self._bounds(df[column])

                result[column] = result[column].clip(
                    lower=lower,
                    upper=upper,
                )

        self._record(
            df,
            result,
            method=self._method,
            outliers_found=len(outliers),
            rows_removed=len(df) - len(result),
        )

        return result

    def _config(self):
        """Return settings for inherited dunder methods."""
        return {
            **super()._config(),
            "columns": self._columns,
            "factor": self._factor,
            "method": self._method,
        }