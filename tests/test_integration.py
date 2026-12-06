"""Integration tests: do the classes work together correctly?"""

import unittest

import numpy as np
import pandas as pd

from rinseframe import DuplicateCleaner, MissingValueCleaner, OutlierCleaner, Pipeline, summarize


class TestIntegration(unittest.TestCase):
    """Run all cleaners together on one messy table."""

    def setUp(self):
        """Prepare a table with a duplicate, an outlier and missing values."""
        self.df = pd.DataFrame({
            "age": [25, 30, np.nan, 30, 200, 27, 28],
            "city": ["CDO", "CDO", "Iligan", "CDO", None, "CDO", "Iligan"],
        })
        self.pipe = Pipeline([
            DuplicateCleaner(),
            OutlierCleaner(columns="age"),
            MissingValueCleaner("median", columns="age"),
        ])

    def test_full_pipeline_output(self):
        result = self.pipe.run(self.df)
        self.assertEqual(result.index.tolist(), [0, 1, 2, 5, 6])
        self.assertEqual(result["age"].tolist(), [25.0, 30.0, 27.5, 27.0, 28.0])

    def test_outliers_are_removed_before_the_median_is_used(self):
        result = self.pipe.run(self.df)
        self.assertEqual(result.loc[2, "age"], 27.5)

    def test_summary_reports_each_step(self):
        self.pipe.run(self.df)
        summary = self.pipe.summary()
        self.assertEqual(summary["rows_before"].iloc[0], 7)
        self.assertEqual(summary["rows_after"].iloc[-1], 5)

    def test_data_quality_improves(self):
        before = summarize(self.df)
        after = summarize(self.pipe.run(self.df))
        self.assertLess(after["duplicate_rows"], before["duplicate_rows"])
        self.assertEqual(after["duplicate_rows"], 0)

    def test_running_twice_gives_the_same_result(self):
        first = self.pipe.run(self.df)
        second = self.pipe.run(self.df)
        pd.testing.assert_frame_equal(first, second)

    def test_clean_data_passes_through_unchanged(self):
        clean = pd.DataFrame({"x": [1.0, 2.0, 3.0, 4.0]})
        result = Pipeline([DuplicateCleaner(), OutlierCleaner(), MissingValueCleaner()]).run(clean)
        pd.testing.assert_frame_equal(result, clean)

    def test_polymorphism_same_call_different_behaviour(self):
        results = {c.name: len(c.apply(self.df)) for c in
                   [DuplicateCleaner(), OutlierCleaner(columns="age"),
                    MissingValueCleaner("drop")]}
        self.assertEqual(results["DuplicateCleaner"], 6)
        self.assertEqual(results["OutlierCleaner"], 6)
        self.assertEqual(results["MissingValueCleaner"], 5)


if __name__ == "__main__":
    unittest.main()
