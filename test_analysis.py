"""Run with python -m unittest -v."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import matplotlib.image as mpimg
import pandas as pd

from analysis import COLUMNS, clean_expenses, run_analysis, summarize_expenses


def make_expenses(*rows):
    return pd.DataFrame(rows, columns=COLUMNS)


class ExpenseAnalysisTests(unittest.TestCase):
    def test_normal_dataset_processing(self):
        source = Path(__file__).with_name("expenses.csv")
        with TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)
            console = StringIO()
            with redirect_stdout(console):
                run_analysis(source, output)
            cleaned = pd.read_csv(output / "clean.csv")
            totals = pd.read_csv(output / "category_totals.csv")
            chart = mpimg.imread(output / "expense_chart.png")

        self.assertEqual(len(cleaned), 20)
        self.assertEqual(cleaned.columns.tolist(), COLUMNS)
        self.assertFalse(cleaned.isna().any().any())
        self.assertEqual(cleaned["Amount"].sum(), 6983)
        self.assertEqual(totals["Total_Amount"].sum(), 6983)
        self.assertEqual(totals.iloc[0].tolist(), ["Utilities", 1938])
        self.assertGreater(chart.shape[1], 600)
        self.assertIn("Original dataset (30 rows)", console.getvalue())

    def test_duplicate_records(self):
        row = ("E01", "2026-07-01", "Food", "Lunch", 120)
        cleaned, report = clean_expenses(make_expenses(row, row))
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(report["duplicates"], 1)

    def test_missing_values(self):
        data = make_expenses(
            ("E01", "2026-07-01", " ", None, 120),
            (None, "2026-07-01", "Food", "Lunch", 120),
            ("E03", None, "Food", "Lunch", 120),
            ("E04", "2026-07-01", "Food", "Lunch", None),
        )
        cleaned, report = clean_expenses(data)
        self.assertEqual(cleaned["Expense_ID"].tolist(), ["E01"])
        self.assertEqual(cleaned.loc[0, "Category"], "Uncategorized")
        self.assertEqual(cleaned.loc[0, "Description"], "No description")
        self.assertEqual(report["missing_values"].tolist(), [1, 1, 1, 1, 1])
        self.assertEqual(report["rejected_rows"], 3)

    def test_invalid_expense_amounts(self):
        amounts = ["oops", -25, 0, "inf", "-inf", "25.50"]
        data = make_expenses(*[
            (f"E{index}", "2026-07-01", "Food", "Lunch", amount)
            for index, amount in enumerate(amounts)
        ])
        cleaned, report = clean_expenses(data)
        self.assertEqual(cleaned["Amount"].tolist(), [25.50])
        self.assertEqual(report["invalid_amounts"], 5)

    def test_invalid_dates(self):
        data = make_expenses(
            ("E01", "2026-02-30", "Food", "Lunch", 120),
            ("E02", "2026-7-01", "Food", "Lunch", 120),
            ("E03", "2026-07-01", "Food", "Lunch", 120),
        )
        cleaned, report = clean_expenses(data)
        self.assertEqual(cleaned["Expense_ID"].tolist(), ["E03"])
        self.assertEqual(report["invalid_dates"], 2)

    def test_empty_datasets(self):
        for contents in ("", ",".join(COLUMNS) + "\n"):
            with self.subTest(contents=contents), TemporaryDirectory() as directory:
                output = Path(directory)
                source = output / "expenses.csv"
                source.write_text(contents, encoding="utf-8")
                with redirect_stdout(StringIO()):
                    run_analysis(source, output)
                self.assertTrue(pd.read_csv(output / "clean.csv").empty)
                self.assertTrue(pd.read_csv(output / "category_totals.csv").empty)
                self.assertTrue((output / "expense_chart.png").is_file())

        cleaned, _ = clean_expenses(make_expenses())
        _, stats, highest = summarize_expenses(cleaned)
        self.assertEqual(stats, {"total": 0, "average": None,
                                 "minimum": None, "maximum": None})
        self.assertIsNone(highest)

    def test_single_record_dataset(self):
        cleaned, _ = clean_expenses(make_expenses(
            ("E01", "2026-07-01", " fOoD ", "Lunch", 125.50)
        ))
        totals, stats, highest = summarize_expenses(cleaned)
        self.assertEqual(totals.iloc[0].tolist(), ["Food", 125.50])
        self.assertEqual(list(stats.values()), [125.50] * 4)
        self.assertEqual(highest, "Food")

    def test_correct_category_wise_totals(self):
        cleaned, _ = clean_expenses(make_expenses(
            ("E01", "2026-07-01", "FOOD ", "Lunch", 100),
            ("E02", "2026-07-02", "food", "Breakfast", 125),
            ("E03", "2026-07-03", "Transport", "Bus", 75),
        ))
        totals, stats, highest = summarize_expenses(cleaned)
        self.assertEqual(totals.values.tolist(), [["Food", 225], ["Transport", 75]])
        self.assertEqual(stats, {"total": 300, "average": 100,
                                 "minimum": 75, "maximum": 125})
        self.assertEqual(highest, "Food")


if __name__ == "__main__":
    unittest.main()
