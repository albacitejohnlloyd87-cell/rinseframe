"""Pipeline that chains several cleaners together (composition)."""

import pandas as pd

from .base import Cleaner
from .utils import merge_sort


class Pipeline:
    """Run a sequence of :class:`Cleaner` objects on a DataFrame.

    The pipeline *contains* cleaners (composition). Cleaners run in order of
    their ``priority`` (lowest first); cleaners with the same priority keep
    the order in which they were added.

    Args:
        cleaners: Optional iterable of cleaners to start with.
    """

    def __init__(self, cleaners=None):
        """Create a pipeline, optionally with starting cleaners."""
        self._steps = []
        self._history = []
        for cleaner in cleaners or []:
            self.add(cleaner)

    def add(self, cleaner):
        """Add a cleaner to the pipeline.

        Args:
            cleaner: Any :class:`Cleaner` subclass instance.

        Returns:
            Pipeline: ``self``, so calls can be chained.

        Raises:
            TypeError: If ``cleaner`` is not a ``Cleaner``.
        """
        if not isinstance(cleaner, Cleaner):
            raise TypeError("only Cleaner objects can be added")
        self._steps.append(cleaner)
        return self

    def run(self, df):
        """Run every cleaner on ``df`` and return the cleaned DataFrame.

        Args:
            df: DataFrame to clean (never modified in place).

        Returns:
            pandas.DataFrame: The fully cleaned DataFrame.
        """
        self._history = []
        result = df.copy()
        for step in merge_sort(self._steps):  # uses Cleaner.__lt__
            result = step.apply(result)  # polymorphic call
            self._history.append({"step": step.name, **step.last_report})
        return result

    def summary(self):
        """Summarise what each step did during the last ``run``.

        Returns:
            pandas.DataFrame: One row per step with its report values.
        """
        return pd.DataFrame(self._history)

    # ---- dunder methods ----------------------------------------------------
    def __len__(self):
        """Return the number of cleaners in the pipeline."""
        return len(self._steps)

    def __iter__(self):
        """Iterate over the cleaners in the order they will run."""
        return iter(merge_sort(self._steps))

    def __getitem__(self, index):
        """Return the cleaner at ``index`` (in the order they will run)."""
        return merge_sort(self._steps)[index]

    def __repr__(self):
        """Return a readable text showing the number of steps."""
        return f"Pipeline(steps={len(self)}: {merge_sort(self._steps)!r})"
