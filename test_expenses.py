import contextlib
import io
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from expenses import main, summarize


class ExpenseReporterTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "expenses.csv"

    def write_csv(self, text):
        self.path.write_text(text, encoding="utf-8")

    def test_groups_categories_and_adds_money_exactly(self):
        self.write_csv(
            "date,category,amount\n"
            "2026-01-02,Groceries,0.10\n"
            "2026-01-03, groceries ,0.20\n"
        )
        totals, count = summarize(self.path)
        self.assertEqual(totals, {"groceries": Decimal("0.30")})
        self.assertEqual(count, 2)

    def test_filters_by_month(self):
        self.write_csv(
            "date,category,amount\n"
            "2026-01-02,Travel,3.00\n"
            "2026-02-02,Travel,9.00\n"
        )
        self.assertEqual(
            summarize(self.path, "2026-01"),
            ({"travel": Decimal("3.00")}, 1),
        )
        self.assertEqual(summarize(self.path, "2026-03"), ({}, 0))

    def test_rejects_invalid_date_and_reports_line(self):
        self.write_csv("date,category,amount\n2026-02-30,Travel,3.00\n")
        with self.assertRaisesRegex(ValueError, "Line 2: date"):
            summarize(self.path)

    def test_rejects_amount_with_more_than_two_decimal_places(self):
        self.write_csv("date,category,amount\n2026-01-02,Travel,3.001\n")
        with self.assertRaisesRegex(ValueError, "Line 2: amount"):
            summarize(self.path)

    def test_rejects_missing_required_column(self):
        self.write_csv("date,category\n2026-01-02,Travel\n")
        with self.assertRaisesRegex(ValueError, r"Missing CSV column\(s\): amount"):
            summarize(self.path)

    def test_cli_reports_missing_file_without_traceback(self):
        errors = io.StringIO()
        with patch("sys.argv", ["expenses.py", str(self.path)]):
            with contextlib.redirect_stderr(errors):
                self.assertEqual(main(), 1)
        self.assertIn("Error: file not found:", errors.getvalue())

    def test_combines_multiple_csv_files(self):
        second = self.path.parent / "expenses_2.csv"
        self.write_csv(
            "date,category,amount\n"
            "2026-01-02,Groceries,10.00\n"
            "2026-01-05,Dining,5.50\n"
        )
        second.write_text(
            "date,category,amount\n"
            "2026-02-01,groceries,12.25\n"
            "2026-02-02,Transport,7.00\n",
            encoding="utf-8",
        )
        totals, count = summarize([self.path, second])
        self.assertEqual(
            totals,
            {
                "groceries": Decimal("22.25"),
                "dining": Decimal("5.50"),
                "transport": Decimal("7.00"),
            },
        )
        self.assertEqual(count, 4)

    def test_filters_by_date_range_and_categories(self):
        self.write_csv(
            "date,category,amount\n"
            "2026-01-01,Groceries,10.00\n"
            "2026-01-10,Groceries,20.00\n"
            "2026-01-15,Dining,15.00\n"
            "2026-01-20,Transport,30.00\n"
        )
        totals, count = summarize(
            self.path,
            start_date=date(2026, 1, 5),
            end_date=date(2026, 1, 18),
            categories=[" Groceries ", "DINING"],
        )
        self.assertEqual(
            totals,
            {"groceries": Decimal("20.00"), "dining": Decimal("15.00")},
        )
        self.assertEqual(count, 2)

    def test_rejects_inverted_date_range(self):
        self.write_csv("date,category,amount\n2026-01-02,Travel,3.00\n")
        with self.assertRaisesRegex(ValueError, "Start date cannot be after end date"):
            summarize(
                self.path,
                start_date=date(2026, 2, 1),
                end_date=date(2026, 1, 1),
            )


if __name__ == "__main__":
    unittest.main()