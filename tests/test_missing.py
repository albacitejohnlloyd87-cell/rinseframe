"""Unit tests for MissingValueCleaner."""

import unittest

import numpy as np
import pandas as pd

from rinseframe import MissingValueCleaner


class TestMissingValueCleaner(unittest.TestCase):
    """Tests for filling and dropping missing values."""

    def setUp(self):
        """Prepare a small table with missing numbers and text."""
        self.df = pd.DataFrame({
            "age": [25.0, np.nan, 35.0, 25.0],
            "city": ["CDO", None, "CDO", "Iligan"],
        })

    def test_mean_fills_numbers(self):
        result = MissingValueCleaner("mean").apply(self.df)
        self.assertAlmostEqual(result.loc[1, "age"], 85 / 3)

    def test_median_fills_numbers(self):
        result = MissingValueCleaner("median").apply(self.df)
        self.assertEqual(result.loc[1, "age"], 25.0)

    def test_mode_fills_text_and_numbers(self):
        result = MissingValueCleaner("mode").apply(self.df)
        self.assertEqual(result.loc[1, "age"], 25.0)
        self.assertEqual(result.loc[1, "city"], "CDO")

    def test_mean_skips_text_columns(self):
        result = MissingValueCleaner("mean").apply(self.df)
        self.assertTrue(pd.isna(result.loc[1, "city"]))

    def test_mean_skips_true_false_columns(self):
        df = pd.DataFrame({"ok": pd.array([True, None, False], dtype="boolean")})
        result = MissingValueCleaner("mean").apply(df)
        self.assertTrue(pd.isna(result.loc[1, "ok"]))

    def test_constant_fills_with_given_value(self):
        result = MissingValueCleaner("constant", fill_value=0, columns="age").apply(self.df)
        self.assertEqual(result.loc[1, "age"], 0)

    def test_constant_requires_fill_value(self):
        with self.assertRaises(ValueError):
            MissingValueCleaner("constant")

    def test_drop_removes_rows_with_missing_values(self):
        result = MissingValueCleaner("drop").apply(self.df)
        self.assertEqual(len(result), 3)
        self.assertFalse(result.isna().any().any())

    def test_columns_limits_the_work(self):
        result = MissingValueCleaner("drop", columns=["city"]).apply(self.df)
        self.assertEqual(len(result), 3)

    def test_invalid_strategy_in_constructor(self):
        with self.assertRaises(ValueError):
            MissingValueCleaner("magic")

    def test_strategy_setter_validates(self):
        cleaner = MissingValueCleaner("mean")
        cleaner.strategy = "median"
        self.assertEqual(cleaner.strategy, "median")
        with self.assertRaises(ValueError):
            cleaner.strategy = "magic"
        self.assertEqual(cleaner.strategy, "median")

    def test_original_is_not_changed(self):
        before = self.df.copy()
        MissingValueCleaner("mean").apply(self.df)
        pd.testing.assert_frame_equal(self.df, before)

    def test_count_missing(self):
        counts = MissingValueCleaner().count_missing(self.df)
        self.assertEqual(counts["age"], 1)
        self.assertEqual(counts["city"], 1)

    def test_report(self):
        cleaner = MissingValueCleaner("mode")
        cleaner.apply(self.df)
        self.assertEqual(cleaner.last_report["missing_before"], 2)
        self.assertEqual(cleaner.last_report["missing_after"], 0)

    def test_equality_and_repr(self):
        self.assertEqual(MissingValueCleaner("mean"), MissingValueCleaner("mean"))
        self.assertNotEqual(MissingValueCleaner("mean"), MissingValueCleaner("median"))
        self.assertIn("strategy='mean'", repr(MissingValueCleaner("mean")))


if __name__ == "__main__":
    unittest.main()
