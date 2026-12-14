"""Check our own algorithms against pandas (pandas is only the answer key)."""

import unittest

import numpy as np
import pandas as pd

from rinseframe import DuplicateCleaner, MissingValueCleaner, OutlierCleaner
from rinseframe.utils import (is_missing, mean, median, merge_sort, mode,
                              positions_of_complete_rows,
                              positions_of_unique_rows, quantile)


def _random_frame(seed, rows=200):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "a": rng.integers(0, 5, rows).astype(float),
        "b": rng.choice(["x", "y", "z", None], rows),
        "c": rng.integers(0, 3, rows),
    })
    df.loc[rng.random(rows) < 0.2, "a"] = np.nan
    return df


class TestIsMissing(unittest.TestCase):
    def test_missing_values(self):
        for value in (None, np.nan, pd.NA, pd.NaT, float("nan")):
            with self.subTest(value=value):
                self.assertTrue(is_missing(value))

    def test_present_values(self):
        for value in (0, 0.0, "", "a", False, 3.5):
            with self.subTest(value=value):
                self.assertFalse(is_missing(value))


class TestAgainstPandas(unittest.TestCase):
    def test_duplicates_match_pandas(self):
        for seed in range(5):
            df = _random_frame(seed)
            for subset in (None, ["a"], ["a", "b"]):
                for keep in ("first", "last", False):
                    with self.subTest(seed=seed, subset=subset, keep=keep):
                        ours = DuplicateCleaner(subset, keep).apply(df)
                        expected = df.drop_duplicates(subset=subset, keep=keep)
                        pd.testing.assert_frame_equal(ours, expected)

    def test_find_duplicates_matches_pandas(self):
        df = _random_frame(7)
        for keep in ("first", "last", False):
            with self.subTest(keep=keep):
                ours = DuplicateCleaner(["a", "b"], keep).find_duplicates(df)
                expected = df[df.duplicated(subset=["a", "b"], keep=keep)]
                pd.testing.assert_frame_equal(ours, expected)

    def test_drop_matches_pandas(self):
        for seed in range(5):
            df = _random_frame(seed)
            for cols in (None, ["a"], ["a", "b"]):
                with self.subTest(seed=seed, cols=cols):
                    ours = MissingValueCleaner("drop", columns=cols).apply(df)
                    expected = df.dropna(subset=cols or list(df.columns))
                    pd.testing.assert_frame_equal(ours, expected)


class TestStatisticsAgainstPandas(unittest.TestCase):
    def test_statistics_match_pandas(self):
        for seed in range(20):
            rng = np.random.default_rng(seed)
            values = rng.integers(-20, 20, int(rng.integers(1, 60))).tolist()
            series = pd.Series(values)
            with self.subTest(seed=seed):
                self.assertEqual(merge_sort(values), sorted(values))
                self.assertAlmostEqual(mean(values), series.mean())
                self.assertAlmostEqual(median(values), series.median())
                self.assertEqual(mode(values), series.mode().iloc[0])
                for q in (0, 0.25, 0.75, 1):
                    self.assertAlmostEqual(quantile(values, q), series.quantile(q))

    def test_filling_matches_pandas(self):
        for seed in range(5):
            df = _random_frame(seed)[["a", "c"]]
            for strategy in ("mean", "median", "mode"):
                with self.subTest(seed=seed, strategy=strategy):
                    value = (df["a"].mode().iloc[0] if strategy == "mode"
                             else getattr(df["a"], strategy)())
                    ours = MissingValueCleaner(strategy).apply(df)
                    pd.testing.assert_series_equal(ours["a"], df["a"].fillna(value))

    def test_clipping_matches_pandas(self):
        for seed in range(10):
            rng = np.random.default_rng(seed)
            df = pd.DataFrame({"a": rng.standard_cauchy(100)})
            df.loc[::9, "a"] = np.nan
            q1, q3 = df["a"].quantile(0.25), df["a"].quantile(0.75)
            low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
            with self.subTest(seed=seed):
                ours = OutlierCleaner(method="clip").apply(df)
                pd.testing.assert_series_equal(ours["a"], df["a"].clip(low, high))


class TestEdgeCases(unittest.TestCase):
    def test_true_false_column_with_gap_is_skipped(self):
        df = pd.DataFrame({"ok": pd.array([True, None, False], dtype="boolean")})
        for strategy in ("mean", "median"):
            pd.testing.assert_frame_equal(MissingValueCleaner(strategy).apply(df), df)

    def test_constant_keeps_its_own_type(self):
        df = pd.DataFrame({"n": [1.0, np.nan], "s": ["x", None]})
        self.assertEqual(MissingValueCleaner("constant", fill_value="0").apply(df)["n"].tolist(), [1.0, "0"])
        self.assertEqual(MissingValueCleaner("constant", fill_value=0).apply(df)["s"].tolist(), ["x", 0])

    def test_number_does_not_become_a_date(self):
        df = pd.DataFrame({"d": pd.to_datetime(["2026-01-01", None])})
        result = MissingValueCleaner("constant", fill_value=0).apply(df)
        self.assertEqual(result.loc[1, "d"], 0)

    def test_all_missing_column_is_left_alone(self):
        df = pd.DataFrame({"a": [np.nan, np.nan]})
        for cleaner in (MissingValueCleaner("mean"), MissingValueCleaner("mode"),
                        OutlierCleaner(method="clip")):
            pd.testing.assert_frame_equal(cleaner.apply(df), df)

    def test_empty_frame(self):
        df = pd.DataFrame({"a": []})
        self.assertEqual(positions_of_unique_rows(df, ["a"]), [])
        self.assertEqual(positions_of_complete_rows(df, ["a"]), [])

    def test_missing_cells_count_as_equal_duplicates(self):
        df = pd.DataFrame({"a": [np.nan, np.nan, 1.0]})
        self.assertEqual(positions_of_unique_rows(df, ["a"]), [0, 2])

    def test_invalid_keep(self):
        with self.assertRaises(ValueError):
            positions_of_unique_rows(pd.DataFrame({"a": [1]}), ["a"], "middle")

    def test_original_index_is_kept(self):
        df = pd.DataFrame({"a": [1, 1, 2]}, index=[10, 20, 30])
        result = DuplicateCleaner().apply(df)
        self.assertEqual(result.index.tolist(), [10, 30])


if __name__ == "__main__":
    unittest.main()
