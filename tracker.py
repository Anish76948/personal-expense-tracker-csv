"""Personal Expense Tracker with persistent CSV storage."""

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

EXPENSES_FILE = "expenses.csv"
FIELDS = ["date", "category", "description", "amount"]
DEFAULT_CATEGORIES = ("Food", "Travel", "Study", "Bills", "Fun")


# Ensure the CSV file exists with its header row before reading or appending.
def ensure_csv_exists(filepath: str | Path = EXPENSES_FILE) -> Path:
    path = Path(filepath)
    if not path.exists() or path.stat().st_size == 0:
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
    return path


# Load all expenses from the CSV file, creating the file with headers if missing.
def load_expenses(filepath: str | Path = EXPENSES_FILE) -> list[dict[str, str]]:
    path = Path(filepath)
    if not path.exists():
        ensure_csv_exists(path)
        return []
    with open(path, "r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return [row for row in reader if row.get("date")]


# Append a single validated expense record to the CSV file.
def save_expense(row: dict[str, str], filepath: str | Path = EXPENSES_FILE) -> None:
    path = ensure_csv_exists(filepath)
    with open(path, "a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writerow({
            "date": row["date"],
            "category": row["category"],
            "description": row["description"],
            "amount": row["amount"],
        })


# Validate a date string in YYYY-MM-DD format.
def parse_date(date_text: str) -> Optional[str]:
    cleaned = date_text.strip()
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m-%d")
        return parsed.strftime("%Y-%m-%d")
    except ValueError:
        return None


# Validate an expense amount string as a finite positive float.
def parse_amount(amount_text: str) -> Optional[float]:
    cleaned = amount_text.strip()
    if not cleaned:
        return None
    try:
        value = float(cleaned)
    except ValueError:
        return None
    if not math.isfinite(value) or value <= 0:
        return None
    return value


# Prompt until the user provides a valid YYYY-MM-DD date.
def read_valid_date(
    prompt: str = "Date (YYYY-MM-DD): ",
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> str:
    while True:
        parsed = parse_date(input_fn(prompt))
        if parsed is not None:
            return parsed
        output_fn("Invalid date. Please use YYYY-MM-DD format (for example, 2026-10-04).")


# Prompt until the user enters a non-empty string, normalizing categories cleanly.
def read_non_empty(
    prompt: str,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> str:
    while True:
        text = input_fn(prompt).strip()
        if text:
            return text
        output_fn("This field cannot be empty.")


# Prompt until the user enters a positive numeric amount.
def read_valid_amount(
    prompt: str = "Amount: ",
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> float:
    while True:
        value = parse_amount(input_fn(prompt))
        if value is not None:
            return value
        output_fn("Invalid amount. Enter a positive number greater than 0 (for example, 120.50).")


# Compute total spending grouped by category, grand total, and biggest single expense.
def summarize_expenses(rows: list[dict[str, str]]) -> dict[str, object]:
    totals: defaultdict[str, float] = defaultdict(float)
    grand_total = 0.0
    biggest: Optional[dict[str, str]] = None
    biggest_amount = -1.0

    for row in rows:
        amount = float(row["amount"])
        totals[row["category"]] += amount
        grand_total += amount
        if amount > biggest_amount:
            biggest_amount = amount
            biggest = row

    sorted_totals = dict(sorted(totals.items(), key=lambda item: (-item[1], item[0])))
    return {
        "by_category": sorted_totals,
        "grand_total": grand_total,
        "biggest": biggest,
        "count": len(rows),
    }


# Filter expense rows by category (case-insensitive).
def filter_by_category(rows: list[dict[str, str]], category: str) -> list[dict[str, str]]:
    target = category.strip().lower()
    return [row for row in rows if row["category"].strip().lower() == target]


# Filter expense rows by YYYY-MM month prefix (first 7 characters of date).
def filter_by_month(rows: list[dict[str, str]], month: str) -> list[dict[str, str]]:
    target = month.strip()
    return [row for row in rows if row["date"][:7] == target]


# Print a list of expense rows in a neat, aligned table.
def display_expenses(rows: list[dict[str, str]], output_fn: Callable[[str], None] = print) -> None:
    if not rows:
        output_fn("No expenses found.")
        return

    output_fn(f"\n{'#':<4}{'Date':<12}{'Category':<12}{'Description':<28}{'Amount':>10}")
    output_fn("-" * 66)
    subtotal = 0.0
    for idx, row in enumerate(rows, start=1):
        amt = float(row["amount"])
        subtotal += amt
        desc = row["description"][:26]
        output_fn(f"{idx:<4}{row['date']:<12}{row['category']:<12}{desc:<28}{amt:>10.2f}")
    output_fn("-" * 66)
    output_fn(f"{'Total':<56}{subtotal:>10.2f}")


# Handle interactive addition of a new expense and immediate persistence to CSV.
def handle_add_expense(
    filepath: str | Path = EXPENSES_FILE,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> dict[str, str]:
    output_fn(f"\nSuggested categories: {', '.join(DEFAULT_CATEGORIES)}")
    date_val = read_valid_date(input_fn=input_fn, output_fn=output_fn)
    category_raw = read_non_empty("Category: ", input_fn=input_fn, output_fn=output_fn)
    category_val = category_raw.title()
    description_val = read_non_empty("Description: ", input_fn=input_fn, output_fn=output_fn)
    amount_val = read_valid_amount(input_fn=input_fn, output_fn=output_fn)

    row = {
        "date": date_val,
        "category": category_val,
        "description": description_val,
        "amount": f"{amount_val:.2f}",
    }
    save_expense(row, filepath=filepath)
    output_fn(f"Saved expense: {date_val} | {category_val} | {description_val} | {amount_val:.2f}")
    return row


# Handle filtering by category or by month (YYYY-MM).
def handle_filter(
    rows: list[dict[str, str]],
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> None:
    output_fn("\nFilter by: 1) Category  2) Month (YYYY-MM)")
    mode = input_fn("Choose filter (1-2): ").strip()
    if mode == "1":
        cat = read_non_empty("Enter category to match: ", input_fn=input_fn, output_fn=output_fn)
        matched = filter_by_category(rows, cat)
        display_expenses(matched, output_fn=output_fn)
    elif mode == "2":
        while True:
            month = input_fn("Enter month (YYYY-MM): ").strip()
            try:
                datetime.strptime(month, "%Y-%m")
                break
            except ValueError:
                output_fn("Invalid month format. Please enter YYYY-MM (for example, 2026-10).")
        matched = filter_by_month(rows, month)
        display_expenses(matched, output_fn=output_fn)
    else:
        output_fn("Invalid filter choice. Returning to main menu.")


# Print category totals, grand total, and biggest single expense.
def handle_summary(rows: list[dict[str, str]], output_fn: Callable[[str], None] = print) -> None:
    if not rows:
        output_fn("No expenses recorded yet.")
        return

    summary = summarize_expenses(rows)
    output_fn("\n=== Expense Summary ===")
    output_fn(f"{'Category':<16}{'Total':>12}")
    output_fn("-" * 28)
    by_category: dict[str, float] = summary["by_category"]  # type: ignore[assignment]
    for category, total in by_category.items():
        output_fn(f"{category:<16}{total:>12.2f}")
    output_fn("-" * 28)
    output_fn(f"{'Grand Total':<16}{summary['grand_total']:>12.2f}")
    output_fn(f"Total entries: {summary['count']}")

    biggest: Optional[dict[str, str]] = summary["biggest"]  # type: ignore[assignment]
    if biggest:
        output_fn(
            f"Biggest single expense: {biggest['description']} "
            f"({biggest['category']}, {biggest['date']}) - {float(biggest['amount']):.2f}"
        )


# Run the main menu loop for the expense tracker.
def main(
    filepath: str | Path = EXPENSES_FILE,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> None:
    ensure_csv_exists(filepath)
    output_fn("=== Personal Expense Tracker ===")

    while True:
        output_fn("\n1) Add  2) View all  3) Filter  4) Summary  5) Quit")
        choice = input_fn("Choose an option (1-5): ").strip()

        if choice == "1":
            handle_add_expense(filepath=filepath, input_fn=input_fn, output_fn=output_fn)
        elif choice == "2":
            display_expenses(load_expenses(filepath), output_fn=output_fn)
        elif choice == "3":
            handle_filter(load_expenses(filepath), input_fn=input_fn, output_fn=output_fn)
        elif choice == "4":
            handle_summary(load_expenses(filepath), output_fn=output_fn)
        elif choice == "5":
            output_fn("Goodbye!")
            break
        else:
            output_fn("Please pick a number from 1 to 5.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
