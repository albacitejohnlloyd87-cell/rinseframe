"""Cleaner that removes duplicate rows."""

from .base import Cleaner
from .utils import as_column_list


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

    def find_duplicates(self, df):
        """Return the rows that are duplicates (without removing them).

        Args:
            df: DataFrame to inspect.

        Returns:
            pandas.DataFrame: The duplicated rows.
        """
        return df[df.duplicated(subset=self._subset, keep=self._keep)]

    def apply(self, df):
        """Drop duplicate rows.

        Args:
            df: DataFrame to clean (not modified in place).

        Returns:
            pandas.DataFrame: Copy of ``df`` without duplicates.
        """
        result = df.drop_duplicates(subset=self._subset, keep=self._keep)
        self._record(df, result, duplicates_removed=len(df) - len(result))
        return result.copy()

    def _config(self):
        """Return this cleaner's settings (used by ``==`` and ``repr``)."""
        config = super()._config()
        config.update(subset=self._subset, keep=self._keep)
        return config
