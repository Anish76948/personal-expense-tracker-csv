# Personal Expense Tracker with CSV

A menu-driven Python CLI application for recording daily expenses by category, persisting them in a UTF-8 CSV file (`expenses.csv`), filtering by category or month, and generating spending summaries.

## Features

- **Persistent CSV Storage**: Uses Python's built-in `csv.DictReader` and `csv.DictWriter` with `newline=""` and `encoding="utf-8"`. Automatically creates `expenses.csv` with the header row if missing.
- **Immediate Input Validation**:
  - Validates dates against `YYYY-MM-DD` via `datetime.strptime`.
  - Validates amounts with `float()` and rejects zero, negative, or non-numeric entries at input time.
- **View & Filter**: Displays expenses in a clean aligned table and supports filtering by category (case-insensitive) or month (`YYYY-MM`).
- **Spending Summary**: Computes per-category totals, grand total, entry count, and the biggest single expense.

## Sample `expenses.csv` Format

```csv
date,category,description,amount
2026-10-03,Food,Campus cafeteria lunch,145.00
2026-10-05,Travel,Metro smart card recharge,300.00
2026-10-08,Study,Python reference notebook,220.00
```

The included [expenses.csv](expenses.csv) contains 12 sample expenses across `2026-10` and `2026-11`.

## How to Run

```bash
python tracker.py
```

## Running Tests

```bash
python -m unittest test_tracker.py -v
```

## Sample Run

See [sample_run.txt](sample_run.txt) and [screenshots/sample_run.png](screenshots/sample_run.png) for a captured run viewing all entries, filtering by category and month, and printing the summary report.
