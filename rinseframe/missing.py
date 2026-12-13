"""Cleaner that handles missing values."""

import pandas as pd

from .base import Cleaner
from .utils import (as_column_list, count_missing_values, is_missing, mean,
                    median, mode, positions_of_complete_rows, present_values)

_VALID_STRATEGIES = ("drop", "mean", "median", "mode", "constant")
_CALCULATORS = {"mean": mean, "median": median, "mode": mode}


class MissingValueCleaner(Cleaner):
    """Handle missing values using a chosen strategy.

    Args:
        strategy: One of ``"drop"``, ``"mean"``, ``"median"``, ``"mode"``
            or ``"constant"``. ``"mean"`` and ``"median"`` skip
            text and True/False columns, which keep their missing values.
        fill_value: Value used when ``strategy="constant"``.
        columns: List of columns to clean. ``None`` means all columns.
        priority: Execution order inside a pipeline.

    Raises:
        ValueError: If ``strategy`` is not valid, or ``constant`` is chosen
            without a ``fill_value``.
    """

    def __init__(self, strategy="mean", fill_value=None, columns=None,
                 priority=20):
        """Create the cleaner and validate its settings."""
        super().__init__(priority=priority)
        self._strategy = "mean"
        self._fill_value = fill_value
        self._columns = as_column_list(columns)
        self.strategy = strategy  # validating setter

    @property
    def strategy(self):
        """str: The current filling strategy."""
        return self._strategy

    @strategy.setter
    def strategy(self, value):
        """Set the strategy.

        Raises:
            ValueError: If ``value`` is not a valid strategy, or is
                ``"constant"`` when no ``fill_value`` was given.
        """
        if value not in _VALID_STRATEGIES:
            raise ValueError(
                f"strategy must be one of {_VALID_STRATEGIES}, got {value!r}")
        if value == "constant" and self._fill_value is None:
            raise ValueError("fill_value is required for strategy='constant'")
        self._strategy = value

    def _target_columns(self, df):
        """Return the columns this cleaner should work on."""
        return self._columns if self._columns is not None else list(df.columns)

    @staticmethod
    def _prepare(series, value):
        """Return ``series`` with a dtype that can hold ``value``.

        Category columns get ``value`` added as a category, and nullable
        integer columns become ``Float64`` when ``value`` has decimals.
        """
        if isinstance(series.dtype, pd.CategoricalDtype):
            if value not in series.cat.categories:
                return series.cat.add_categories([value])
        elif (pd.api.types.is_extension_array_dtype(series.dtype)
                and pd.api.types.is_integer_dtype(series.dtype)
                and pd.api.types.is_float(value)
                and not float(value).is_integer()):
            return series.astype("Float64")
        return series

    @classmethod
    def _fill(cls, series, value):
        """Return a copy of ``series`` with missing cells set to ``value``.

        Time complexity: O(n).
        """
        series = cls._prepare(series, value)
        filled = [value if is_missing(v) else v for v in series.tolist()]
        dtype = series.dtype
        # do not silently convert the fill value to the column's type
        types = pd.api.types
        if isinstance(value, str):
            mismatch = types.is_numeric_dtype(dtype)
        elif isinstance(value, bool):
            mismatch = not (types.is_bool_dtype(dtype)
                            or types.is_object_dtype(dtype)
                            or isinstance(dtype, pd.CategoricalDtype))
        else:
            mismatch = (types.is_bool_dtype(dtype)
                        or isinstance(dtype, pd.StringDtype)
                        # a number must not turn into a date near 1970
                        or (dtype.kind in "mM" and types.is_number(value)))
        if mismatch:
            dtype = object
        try:
            return pd.Series(filled, index=series.index, dtype=dtype,
                             name=series.name)
        except (TypeError, ValueError):
            return pd.Series(filled, index=series.index, dtype=object,
                             name=series.name)

    def count_missing(self, df):
        """Count missing values per column.

        Args:
            df: DataFrame to inspect.

        Returns:
            pandas.Series: Number of missing values for each target column.
        """
        cols = self._target_columns(df)
        counts = [count_missing_values(df[col].tolist()) for col in cols]
        return pd.Series(counts, index=cols, dtype="int64")

    def apply(self, df):
        """Fill or drop missing values according to the strategy.

        Args:
            df: DataFrame to clean (not modified in place).

        Returns:
            pandas.DataFrame: Cleaned copy of ``df``.
        """
        result = df.copy()
        cols = self._target_columns(result)
        missing_before = int(self.count_missing(result).to_numpy().sum())

        if self._strategy == "drop":
            result = result.iloc[positions_of_complete_rows(result, cols)]
        else:
            for col in cols:
                values = result[col].tolist()
                if count_missing_values(values) == 0:
                    continue
                if self._strategy == "constant":
                    value = self._fill_value
                else:
                    if self._strategy in ("mean", "median") and (
                            not pd.api.types.is_numeric_dtype(result[col])
                            or pd.api.types.is_bool_dtype(result[col])):
                        continue  # mean/median only make sense for numbers
                    present = present_values(values)
                    if not present:
                        continue  # nothing to calculate from
                    value = _CALCULATORS[self._strategy](present)
                result[col] = self._fill(result[col], value)

        missing_after = int(self.count_missing(result).to_numpy().sum())
        self._record(df, result, missing_before=missing_before,
                     missing_after=missing_after)
        return result

    def _config(self):
        """Return this cleaner's settings (used by ``==`` and ``repr``)."""
        config = super()._config()
        config.update(strategy=self._strategy, fill_value=self._fill_value,
                      columns=self._columns)
        return config
