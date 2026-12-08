"""Unit tests for the Personal Expense Tracker with CSV persistence."""

import os
import tempfile
import unittest

import tracker


class TestExpenseTracker(unittest.TestCase):
    def test_auto_creates_csv_with_header_and_persists_across_reloads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = os.path.join(tmp_dir, "expenses.csv")
            # Loading a missing file creates it with headers and returns [].
            initial = tracker.load_expenses(csv_path)
            self.assertEqual(initial, [])
            self.assertTrue(os.path.exists(csv_path))

            tracker.save_expense(
                {
                    "date": "2026-10-04",
                    "category": "Food",
                    "description": "Lunch",
                    "amount": "120.50",
                },
                filepath=csv_path,
            )
            tracker.save_expense(
                {
                    "date": "2026-11-01",
                    "category": "Travel",
                    "description": "Bus pass",
                    "amount": "250.00",
                },
                filepath=csv_path,
            )

            reloaded = tracker.load_expenses(csv_path)
            self.assertEqual(len(reloaded), 2)
            self.assertEqual(reloaded[0]["description"], "Lunch")
            self.assertEqual(reloaded[1]["category"], "Travel")

    def test_date_and_amount_validation(self) -> None:
        self.assertEqual(tracker.parse_date("2026-10-04"), "2026-10-04")
        self.assertIsNone(tracker.parse_date("2026-02-30"))
        self.assertIsNone(tracker.parse_date("04-10-2026"))
        self.assertIsNone(tracker.parse_date(""))

        self.assertEqual(tracker.parse_amount("120.5"), 120.5)
        self.assertIsNone(tracker.parse_amount("-10"))
        self.assertIsNone(tracker.parse_amount("0"))
        self.assertIsNone(tracker.parse_amount("abc"))
        self.assertIsNone(tracker.parse_amount("nan"))

    def test_filters_and_summary_on_sample_csv(self) -> None:
        sample_csv = os.path.join(os.path.dirname(__file__), "expenses.csv")
        rows = tracker.load_expenses(sample_csv)
        self.assertGreaterEqual(len(rows), 10)

        oct_rows = tracker.filter_by_month(rows, "2026-10")
        nov_rows = tracker.filter_by_month(rows, "2026-11")
        self.assertEqual(len(oct_rows), 6)
        self.assertEqual(len(nov_rows), 6)

        food_rows = tracker.filter_by_category(rows, "food")
        self.assertEqual(len(food_rows), 3)

        summary = tracker.summarize_expenses(rows)
        self.assertAlmostEqual(summary["grand_total"], 3364.50, places=2)  # type: ignore[arg-type]
        biggest = summary["biggest"]
        assert isinstance(biggest, dict)
        self.assertEqual(biggest["description"], "Hostel Wi-Fi share")

    def test_interactive_menu_flow_with_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = os.path.join(tmp_dir, "expenses.csv")
            inputs = iter([
                "1",
                "bad-date", "2026-10-15",
                "study",
                "Algorithms book",
                "-50", "abc", "400",
                "2",
                "3", "2", "2026-10",
                "4",
                "5",
            ])
            outputs: list[str] = []
            tracker.main(
                filepath=csv_path,
                input_fn=lambda _: next(inputs),
                output_fn=outputs.append,
            )
            joined = "\n".join(outputs)
            self.assertIn("Invalid date.", joined)
            self.assertIn("Invalid amount.", joined)
            self.assertIn("Saved expense: 2026-10-15 | Study | Algorithms book | 400.00", joined)
            self.assertIn("Grand Total", joined)
            self.assertIn("Goodbye!", joined)


if __name__ == "__main__":
    unittest.main()
