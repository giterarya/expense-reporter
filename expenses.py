import argparse
import csv
import re
import sys
from collections import defaultdict
from collections.abc import Iterable
from datetime import date
from decimal import Decimal
from pathlib import Path


AMOUNT_PATTERN = re.compile(r"[0-9]{1,12}(?:\.[0-9]{1,2})?")
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
MONTH_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}")


def normalize_category(value: str) -> str:
    """Normalize category whitespace and case for consistent matching."""
    return " ".join(value.split()).casefold()


def parse_month(value: str) -> str:
    """Validate a YYYY-MM argument before opening the CSV."""
    try:
        if not MONTH_PATTERN.fullmatch(value):
            raise ValueError
        date.fromisoformat(f"{value}-01")
    except ValueError:
        raise argparse.ArgumentTypeError(
            "use a real month in YYYY-MM format, such as 2026-01"
        ) from None
    return value


def parse_date(value: str) -> date:
    """Validate a YYYY-MM-DD date argument."""
    try:
        if not DATE_PATTERN.fullmatch(value):
            raise ValueError
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "use a real date in YYYY-MM-DD format, such as 2026-01-15"
        ) from None


def _summarize_single_file(
    path: Path,
    totals: dict[str, Decimal],
    month: str | None,
    start_date: date | None,
    end_date: date | None,
    allowed_categories: set[str] | None,
    prefix_filename: bool,
) -> int:
    """Accumulate matching rows from one CSV file into totals and return count."""
    count = 0
    prefix = f"{path.name}: " if prefix_filename else ""

    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        required = {"date", "category", "amount"}

        try:
            headers = reader.fieldnames or []
            missing = required - set(headers)
            if missing:
                raise ValueError(
                    f"{prefix}Missing CSV column(s): {', '.join(sorted(missing))}"
                )
            if len(headers) != len(set(headers)):
                raise ValueError(f"{prefix}CSV headers must be unique.")

            for row in reader:
                line = reader.line_num

                if None in row or any(value is None for value in row.values()):
                    raise ValueError(f"{prefix}Line {line}: wrong number of columns.")

                raw_date = row["date"].strip()
                try:
                    if not DATE_PATTERN.fullmatch(raw_date):
                        raise ValueError
                    expense_date = date.fromisoformat(raw_date)
                except ValueError:
                    raise ValueError(
                        f"{prefix}Line {line}: date must be a real date in YYYY-MM-DD format."
                    ) from None

                category = normalize_category(row["category"])
                if not category:
                    raise ValueError(f"{prefix}Line {line}: category is empty.")

                raw_amount = row["amount"].strip()
                if not AMOUNT_PATTERN.fullmatch(raw_amount):
                    raise ValueError(
                        f"{prefix}Line {line}: amount must be a plain number with "
                        "up to 12 digits before the decimal and up to 2 after it."
                    )

                amount = Decimal(raw_amount)
                if amount <= 0:
                    raise ValueError(
                        f"{prefix}Line {line}: amount must be greater than zero."
                    )

                if month is not None and expense_date.isoformat()[:7] != month:
                    continue
                if start_date is not None and expense_date < start_date:
                    continue
                if end_date is not None and expense_date > end_date:
                    continue
                if allowed_categories is not None and category not in allowed_categories:
                    continue

                totals[category] += amount
                count += 1

        except csv.Error as error:
            raise ValueError(
                f"{prefix}Malformed CSV near line {reader.line_num}: {error}"
            ) from None

    return count


def summarize(
    paths: Path | str | Iterable[Path | str],
    month: str | None = None,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    categories: Iterable[str] | None = None,
) -> tuple[dict[str, Decimal], int]:
    """Return category totals and matching expense count across one or more CSVs."""
    if isinstance(paths, (Path, str)):
        file_list = [Path(paths)]
    else:
        file_list = [Path(p) for p in paths]

    if not file_list:
        raise ValueError("Provide at least one CSV file.")
    if start_date is not None and end_date is not None and start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    allowed_categories: set[str] | None = None
    if categories is not None:
        normalized = {normalize_category(c) for c in categories if normalize_category(c)}
        if normalized:
            allowed_categories = normalized

    totals: dict[str, Decimal] = defaultdict(Decimal)
    count = 0
    prefix_filename = len(file_list) > 1

    for path in file_list:
        count += _summarize_single_file(
            path,
            totals,
            month,
            start_date,
            end_date,
            allowed_categories,
            prefix_filename,
        )

    return dict(totals), count


def _describe_date_filter(
    month: str | None, start_date: date | None, end_date: date | None
) -> str:
    if month is not None:
        return month
    if start_date is not None and end_date is not None:
        return f"{start_date.isoformat()} to {end_date.isoformat()}"
    if start_date is not None:
        return f"from {start_date.isoformat()}"
    if end_date is not None:
        return f"up to {end_date.isoformat()}"
    return "all dates"


def format_report(
    totals: dict[str, Decimal],
    count: int,
    month: str | None = None,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    categories: Iterable[str] | None = None,
    files_count: int = 1,
) -> str:
    """Format a human-readable expense summary report."""
    date_label = _describe_date_filter(month, start_date, end_date)
    lines = [f"Expense report: {date_label}"]

    if files_count > 1:
        lines.append(f"Files combined: {files_count}")

    if categories is not None:
        cat_list = sorted(
            {normalize_category(c) for c in categories if normalize_category(c)}
        )
        if cat_list:
            lines.append(f"Categories: {', '.join(cat_list)}")

    if not count:
        lines.append("No expenses found for this report.")
        return "\n".join(lines)

    lines.append(f"Transactions: {count}")
    lines.append("")

    ranked = sorted(totals.items(), key=lambda item: (-item[1], item[0]))
    width = max(len("Total"), *(len(category) for category in totals))

    for category, amount in ranked:
        lines.append(f"{category:<{width}}  {amount:>10,.2f}")

    lines.append("-" * (width + 12))
    lines.append(f"{'Total':<{width}}  {sum(totals.values()):>10,.2f}")
    return "\n".join(lines)


def split_categories(values: Iterable[str] | None) -> list[str] | None:
    """Split comma-separated category strings into a clean list, or None if empty."""
    if not values:
        return None
    result: list[str] = []
    for item in values:
        for part in item.split(","):
            if part.strip():
                result.append(part.strip())
    return result or None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Summarize expenses from one or more CSVs in a single currency."
    )
    parser.add_argument(
        "csv_files", nargs="+", type=Path, help="path(s) to your expense CSV file(s)"
    )
    parser.add_argument("--month", type=parse_month, help="filter by YYYY-MM")
    parser.add_argument(
        "--from",
        dest="start_date",
        type=parse_date,
        help="start date inclusive (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--to",
        dest="end_date",
        type=parse_date,
        help="end date inclusive (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--category",
        action="append",
        dest="categories",
        help="filter by category (repeatable or comma-separated)",
    )
    args = parser.parse_args()

    categories = split_categories(args.categories)

    try:
        totals, count = summarize(
            args.csv_files,
            args.month,
            start_date=args.start_date,
            end_date=args.end_date,
            categories=categories,
        )
    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print("Error: save your CSV with UTF-8 encoding.", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(
        format_report(
            totals,
            count,
            args.month,
            start_date=args.start_date,
            end_date=args.end_date,
            categories=categories,
            files_count=len(args.csv_files),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())