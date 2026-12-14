"""Unit tests for the abstract Cleaner base class."""

import unittest

import pandas as pd

from rinseframe import Cleaner, DuplicateCleaner, MissingValueCleaner, OutlierCleaner


class _Dummy(Cleaner):
    """Smallest possible cleaner, used to test the base class."""

    def apply(self, df):
        """Return an unchanged copy."""
        result = df.copy()
        self._record(df, result)
        return result


class TestCleaner(unittest.TestCase):
    """Tests for shared behaviour in Cleaner."""

    def test_cannot_create_abstract_class(self):
        with self.assertRaises(TypeError):
            Cleaner()

    def test_default_name_is_class_name(self):
        self.assertEqual(_Dummy().name, "_Dummy")

    def test_custom_name(self):
        self.assertEqual(_Dummy(name="mine").name, "mine")

    def test_priority_setter_accepts_int(self):
        cleaner = _Dummy()
        cleaner.priority = 5
        self.assertEqual(cleaner.priority, 5)

    def test_priority_rejects_non_int(self):
        for bad in ("high", 1.5, True, None):
            with self.assertRaises(TypeError):
                _Dummy(priority=bad)

    def test_last_report_is_a_copy(self):
        cleaner = _Dummy()
        cleaner.apply(pd.DataFrame({"a": [1]}))
        cleaner.last_report["rows_before"] = 999
        self.assertEqual(cleaner.last_report["rows_before"], 1)

    def test_call_is_shortcut_for_apply(self):
        df = pd.DataFrame({"a": [1, 2]})
        self.assertTrue(_Dummy()(df).equals(df))

    def test_equality_uses_class_and_settings(self):
        self.assertEqual(DuplicateCleaner(), DuplicateCleaner())
        self.assertNotEqual(DuplicateCleaner(keep="last"), DuplicateCleaner())
        self.assertNotEqual(DuplicateCleaner(), MissingValueCleaner())
        self.assertNotEqual(DuplicateCleaner(), "text")

    def test_less_than_compares_priority(self):
        self.assertTrue(DuplicateCleaner() < MissingValueCleaner())
        with self.assertRaises(TypeError):
            DuplicateCleaner() < 5

    def test_sorted_orders_by_priority(self):
        names = [c.name for c in sorted([MissingValueCleaner(), OutlierCleaner(), DuplicateCleaner()])]
        self.assertEqual(names, ["DuplicateCleaner", "OutlierCleaner", "MissingValueCleaner"])

    def test_repr_shows_class_and_settings(self):
        text = repr(DuplicateCleaner(keep="last"))
        self.assertIn("DuplicateCleaner", text)
        self.assertIn("keep='last'", text)


if __name__ == "__main__":
    unittest.main()
