"""Unit tests for DuplicateCleaner."""

import unittest

import pandas as pd

from rinseframe import DuplicateCleaner


class TestDuplicateCleaner(unittest.TestCase):
    """Tests for finding and removing duplicate rows."""

    def setUp(self):
        """Prepare a table with one exact duplicate and one partial one."""
        self.df = pd.DataFrame({
            "id": [1, 2, 2, 3],
            "name": ["a", "b", "b", "b"],
        })

    def test_removes_exact_duplicates(self):
        result = DuplicateCleaner().apply(self.df)
        self.assertEqual(result["id"].tolist(), [1, 2, 3])

    def test_subset_compares_only_chosen_columns(self):
        result = DuplicateCleaner(subset="name").apply(self.df)
        self.assertEqual(result["id"].tolist(), [1, 2])

    def test_keep_last(self):
        result = DuplicateCleaner(keep="last").apply(self.df)
        self.assertEqual(result.index.tolist(), [0, 2, 3])

    def test_keep_false_drops_every_copy(self):
        result = DuplicateCleaner(keep=False).apply(self.df)
        self.assertEqual(result["id"].tolist(), [1, 3])

    def test_invalid_keep(self):
        with self.assertRaises(ValueError):
            DuplicateCleaner(keep="middle")

    def test_find_duplicates_does_not_remove(self):
        found = DuplicateCleaner().find_duplicates(self.df)
        self.assertEqual(len(found), 1)
        self.assertEqual(len(self.df), 4)

    def test_original_is_not_changed(self):
        before = self.df.copy()
        DuplicateCleaner().apply(self.df)
        pd.testing.assert_frame_equal(self.df, before)

    def test_report(self):
        cleaner = DuplicateCleaner()
        cleaner.apply(self.df)
        self.assertEqual(cleaner.last_report["duplicates_removed"], 1)
        self.assertEqual(cleaner.last_report["rows_after"], 3)

    def test_subset_property_returns_a_copy(self):
        cleaner = DuplicateCleaner(subset=["id"])
        cleaner.subset.append("name")
        self.assertEqual(cleaner.subset, ["id"])

    def test_no_duplicates_leaves_data_the_same(self):
        clean = pd.DataFrame({"a": [1, 2, 3]})
        pd.testing.assert_frame_equal(DuplicateCleaner().apply(clean), clean)


if __name__ == "__main__":
    unittest.main()
