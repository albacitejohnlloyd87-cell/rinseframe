"""Unit tests for the helper functions."""

import unittest

import numpy as np
import pandas as pd

from rinseframe import summarize
from rinseframe.utils import as_column_list


class TestUtils(unittest.TestCase):
    """Tests for summarize and as_column_list."""

    def test_summarize(self):
        df = pd.DataFrame({"a": [1, 2, np.nan], "b": ["x", "y", None]})
        self.assertEqual(
            summarize(df),
            {"rows": 3, "columns": 2, "missing_values": 2,
             "duplicate_rows": 0, "numeric_columns": 1},
        )

    def test_summarize_counts_duplicates(self):
        df = pd.DataFrame({"a": [1, 1]})
        self.assertEqual(summarize(df)["duplicate_rows"], 1)

    def test_as_column_list(self):
        self.assertIsNone(as_column_list(None))
        self.assertEqual(as_column_list("a"), ["a"])
        self.assertEqual(as_column_list(("a", "b")), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
