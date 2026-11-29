"""rinseframe - a small OOP library for cleaning pandas DataFrames.

Typical usage::

    import pandas as pd
    from rinseframe import Pipeline, MissingValueCleaner, DuplicateCleaner

    pipe = Pipeline().add(DuplicateCleaner()).add(MissingValueCleaner("median"))
    clean_df = pipe.run(pd.read_csv("data.csv"))
"""

from .base import Cleaner
from .missing import MissingValueCleaner
from .duplicates import DuplicateCleaner
from .outliers import OutlierCleaner
from .pipeline import Pipeline
from .utils import summarize

__version__ = "0.1.0"

__all__ = [
    "Cleaner",
    "MissingValueCleaner",
    "DuplicateCleaner",
    "OutlierCleaner",
    "Pipeline",
    "summarize",
    "__version__",
]
