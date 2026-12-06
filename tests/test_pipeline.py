"""Unit tests for Pipeline (composition of cleaners)."""

import unittest

import numpy as np
import pandas as pd

from rinseframe import DuplicateCleaner, MissingValueCleaner, OutlierCleaner, Pipeline


class TestPipeline(unittest.TestCase):
    """Tests for building and running a pipeline."""

    def setUp(self):
        """Prepare a messy table."""
        self.df = pd.DataFrame({
            "age": [25, 30, np.nan, 30, 200, 27, 28],
            "city": ["CDO", "CDO", "Iligan", "CDO", None, "CDO", "Iligan"],
        })

    def test_add_returns_self_for_chaining(self):
        pipe = Pipeline()
        self.assertIs(pipe.add(DuplicateCleaner()), pipe)

    def test_add_rejects_non_cleaners(self):
        with self.assertRaises(TypeError):
            Pipeline().add("not a cleaner")

    def test_constructor_accepts_cleaners(self):
        self.assertEqual(len(Pipeline([DuplicateCleaner(), MissingValueCleaner()])), 2)

    def test_cleaners_run_in_priority_order(self):
        pipe = Pipeline([MissingValueCleaner(), OutlierCleaner(), DuplicateCleaner()])
        names = [step.name for step in pipe]
        self.assertEqual(names, ["DuplicateCleaner", "OutlierCleaner", "MissingValueCleaner"])

    def test_getitem_matches_run_order(self):
        pipe = Pipeline([MissingValueCleaner(), DuplicateCleaner()])
        self.assertEqual(pipe[0].name, "DuplicateCleaner")
        self.assertEqual(pipe[-1].name, "MissingValueCleaner")

    def test_equal_priority_keeps_order_added(self):
        first = DuplicateCleaner(priority=5)
        second = MissingValueCleaner(priority=5)
        self.assertEqual(list(Pipeline([first, second])), [first, second])

    def test_run_never_changes_the_original(self):
        before = self.df.copy()
        Pipeline([DuplicateCleaner(), MissingValueCleaner()]).run(self.df)
        pd.testing.assert_frame_equal(self.df, before)

    def test_empty_pipeline_returns_a_copy(self):
        result = Pipeline().run(self.df)
        pd.testing.assert_frame_equal(result, self.df)
        self.assertIsNot(result, self.df)

    def test_summary_has_one_row_per_step(self):
        pipe = Pipeline([DuplicateCleaner(), OutlierCleaner(columns="age")])
        pipe.run(self.df)
        summary = pipe.summary()
        self.assertEqual(len(summary), 2)
        self.assertEqual(summary["step"].tolist(), ["DuplicateCleaner", "OutlierCleaner"])

    def test_summary_before_run_is_empty(self):
        self.assertEqual(len(Pipeline([DuplicateCleaner()]).summary()), 0)

    def test_repr_mentions_steps(self):
        self.assertIn("steps=1", repr(Pipeline([DuplicateCleaner()])))


if __name__ == "__main__":
    unittest.main()
