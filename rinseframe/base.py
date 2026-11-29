"""Abstract base class shared by every cleaner in rinseframe."""

from abc import ABC, abstractmethod

import pandas as pd


class Cleaner(ABC):
    """Abstract parent of all cleaners (inheritance + polymorphism).

    Subclasses must implement :meth:`apply`. Each cleaner has a name, a
    priority (lower numbers run first inside a ``Pipeline``) and keeps a
    small report of what the last call to ``apply`` changed.

    Args:
        name: Optional display name. Defaults to the class name.
        priority: Integer that decides the order of execution in a pipeline.
    """

    def __init__(self, name=None, priority=0):
        """Create a cleaner with a name and a priority."""
        self._name = name or self.__class__.__name__
        self._priority = 0
        self._last_report = {}
        self.priority = priority  # goes through the validating setter

    # ---- encapsulation: private attributes with accessors ----------------
    @property
    def name(self):
        """str: Display name of the cleaner (read-only)."""
        return self._name

    @property
    def priority(self):
        """int: Execution order inside a pipeline (lower runs first)."""
        return self._priority

    @priority.setter
    def priority(self, value):
        """Set the priority.

        Raises:
            TypeError: If ``value`` is not an integer.
        """
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("priority must be an integer")
        self._priority = value

    @property
    def last_report(self):
        """dict: Copy of the report produced by the most recent ``apply``."""
        return dict(self._last_report)

    # ---- polymorphic interface -------------------------------------------
    @abstractmethod
    def apply(self, df):
        """Clean ``df`` and return a new DataFrame.

        Args:
            df: The pandas DataFrame to clean. It is never modified in place.

        Returns:
            pandas.DataFrame: A cleaned copy of ``df``.
        """

    def _config(self):
        """Return the settings that define this cleaner (used by ``==``)."""
        return {"priority": self._priority}

    def _record(self, before, after, **extra):
        """Store a report comparing the DataFrame before and after cleaning.

        Args:
            before: DataFrame received by ``apply``.
            after: DataFrame returned by ``apply``.
            **extra: Any extra values to keep in the report.
        """
        self._last_report = {
            "rows_before": len(before),
            "rows_after": len(after),
            **extra,
        }

    # ---- dunder methods ----------------------------------------------------
    def __call__(self, df):
        """Allow ``cleaner(df)`` as a shortcut for ``cleaner.apply(df)``."""
        return self.apply(df)

    def __repr__(self):
        """Return a readable text such as ``DuplicateCleaner(priority=10)``."""
        settings = ", ".join(f"{k}={v!r}" for k, v in self._config().items())
        return f"{self.__class__.__name__}({settings})"

    def __eq__(self, other):
        """Two cleaners are equal if they have the same class and settings."""
        if not isinstance(other, Cleaner):
            return NotImplemented
        return type(self) is type(other) and self._config() == other._config()

    def __lt__(self, other):
        """Compare cleaners by priority so ``sorted()`` can order them."""
        if not isinstance(other, Cleaner):
            return NotImplemented
        return self._priority < other._priority
