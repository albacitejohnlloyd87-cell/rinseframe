"""Demonstration of rinseframe: clean a messy table step by step.

Run it from the project folder with::

    python demo.py
"""

import numpy as np
import pandas as pd

from rinseframe import (DuplicateCleaner, MissingValueCleaner, OutlierCleaner,
                        Pipeline, summarize)

pd.set_option("display.width", 100)
pd.set_option("display.max_columns", 20)


def make_messy_data():
    """Return a small student table with a duplicate, an outlier and gaps."""
    return pd.DataFrame({
        "student": ["Ana", "Ben", "Cara", "Ben", "Dino", "Ella", "Fe", "Gil"],
        "age":     [19, 20, np.nan, 20, 200, 21, 19, 22],
        "score":   [88, 92, 79, 92, 85, np.nan, 90, 87],
        "city":    ["CDO", "Iligan", "CDO", "Iligan", "CDO", None, "Iligan", "CDO"],
    })


def show(title):
    """Print a section heading."""
    print(f"\n=== {title} ===")


def main():
    """Run every part of the demo."""
    df = make_messy_data()

    show("1. The messy data")
    print(df)
    print("Quality summary:", summarize(df))

    show("2. One cleaner at a time (each returns a new DataFrame)")
    for cleaner in (DuplicateCleaner(subset="student"),
                    OutlierCleaner(columns="age", method="clip"),
                    MissingValueCleaner("median", columns=["age", "score"])):
        result = cleaner.apply(df)          # same call, different behaviour
        print(f"{cleaner.name:20} rows {len(df)} -> {len(result)} | {cleaner.last_report}")

    show("3. Cleaners are objects: print, compare and sort them")
    mixed = [MissingValueCleaner(), OutlierCleaner(), DuplicateCleaner()]
    print("repr:", mixed[0])
    print("equal settings:", MissingValueCleaner("mean") == MissingValueCleaner("mean"))
    print("run order:", [c.name for c in sorted(mixed)])

    show("4. Encapsulation: a setter checks the value")
    cleaner = MissingValueCleaner("mean")
    cleaner.strategy = "median"
    print("strategy is now:", cleaner.strategy)
    try:
        cleaner.strategy = "magic"
    except ValueError as error:
        print("rejected:", error)

    show("5. Pipeline: chain the cleaners (composition)")
    pipe = (Pipeline()
            .add(DuplicateCleaner(subset="student"))
            .add(MissingValueCleaner("median", columns=["age", "score"]))
            .add(MissingValueCleaner("mode", columns=["city"], priority=25))
            .add(OutlierCleaner(columns="age")))
    print(f"The pipeline has {len(pipe)} steps, in this order:")
    for step in pipe:
        print("  ", step)
    clean = pipe.run(df)
    print()
    print(clean)

    show("6. What each step changed")
    print(pipe.summary().astype(object).fillna("").to_string(index=False))

    show("7. Before and after")
    print("before:", summarize(df))
    print("after: ", summarize(clean))
    print("original data untouched:", len(df), "rows")


if __name__ == "__main__":
    main()
