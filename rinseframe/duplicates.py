"""Cleaner that removes duplicate rows."""

from .base import Cleaner
from .utils import as_column_list, positions_of_unique_rows


class DuplicateCleaner(Cleaner):
    """Remove duplicate rows.

    Args:
        subset: Columns used to decide if two rows are duplicates.
            ``None`` compares every column.
        keep: Which copy to keep: ``"first"``, ``"last"`` or ``False``
            (drop all copies).
        priority: Execution order inside a pipeline.
    """

    def __init__(self, subset=None, keep="first", priority=10):
        """Create the cleaner and validate ``keep``."""
        super().__init__(priority=priority)
        if keep not in ("first", "last", False):
            raise ValueError("keep must be 'first', 'last' or False")
        self._subset = as_column_list(subset)
        self._keep = keep

    @property
    def subset(self):
        """list or None: Columns used to detect duplicates."""
        return None if self._subset is None else list(self._subset)

    def _columns_for(self, df):
        """Return the columns that define a duplicate for ``df``."""
        return self._subset if self._subset is not None else list(df.columns)

    def find_duplicates(self, df):
        """Return the rows that are duplicates (without removing them).

        Args:
            df: DataFrame to inspect.

        Returns:
            pandas.DataFrame: The duplicated rows.
        """
        kept = set(positions_of_unique_rows(df, self._columns_for(df), self._keep))
        extra = [pos for pos in range(len(df)) if pos not in kept]
        return df.iloc[extra]

    def apply(self, df):
        """Drop duplicate rows.

        Args:
            df: DataFrame to clean (not modified in place).

        Returns:
            pandas.DataFrame: Copy of ``df`` without duplicates.
        """
        kept = positions_of_unique_rows(df, self._columns_for(df), self._keep)
        result = df.iloc[kept].copy()
        self._record(df, result, duplicates_removed=len(df) - len(result))
        return result

    def _config(self):
        """Return this cleaner's settings (used by ``==`` and ``repr``)."""
        config = super()._config()
        config.update(subset=self._subset, keep=self._keep)
        return config
