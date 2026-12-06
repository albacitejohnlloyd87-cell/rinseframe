import unittest

import pandas as pd

from rinseframe.outliers import OutlierCleaner


class TestOutlierCleaner(unittest.TestCase):
    """Unit tests for the OutlierCleaner class."""

    def setUp(self):
        """Prepare a sample dataset."""
        self.df = pd.DataFrame({
            "age": [20, 22, 24, 26, 28, 30, 100]
        })

    def test_find_outliers(self):
        cleaner = OutlierCleaner(columns=["age"])
        result = cleaner.find_outliers(self.df)

        # find_outliers returns a True/False mask: one value per row
        self.assertEqual(result.tolist(), [False] * 6 + [True])
        self.assertEqual(self.df[result]["age"].tolist(), [100])

    def test_drop_outliers(self):
        cleaner = OutlierCleaner(method="drop")
        result = cleaner.apply(self.df)

        self.assertEqual(len(result), 6)

    def test_clip_outliers(self):
        cleaner = OutlierCleaner(method="clip")
        result = cleaner.apply(self.df)

        self.assertEqual(len(result), 7)
        self.assertEqual(result["age"].max(), 38)

    def test_invalid_factor(self):
        with self.assertRaises(ValueError):
            OutlierCleaner(factor=-1)

    def test_original_unchanged(self):
        cleaner = OutlierCleaner()
        cleaner.apply(self.df)

        self.assertEqual(self.df["age"].max(), 100)

    def test_report(self):
        cleaner = OutlierCleaner()
        cleaner.apply(self.df)

        self.assertEqual(
            cleaner.last_report["outlier_rows"], 1
        )

    def test_equality(self):
        self.assertEqual(
            OutlierCleaner(),
            OutlierCleaner(),
        )

        self.assertNotEqual(
            OutlierCleaner(method="drop"),
            OutlierCleaner(method="clip"),
        )


if __name__ == "__main__":
    unittest.main()
