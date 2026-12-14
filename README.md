# Expense Reporter

A simple, beginner-friendly Python tool that reads one or more expense CSV files, adds up your spending by category using exact decimal math, and prints a clean summary report.

---

## Project Files

- `menu.py` — **Interactive menu (recommended for beginners)**. Lets you pick common report options by number, select one or multiple CSV files, and filter by month, date range, or category.
- `expenses.py` — **Core engine & command-line tool**. Reads, validates, and summarizes CSV files.
- `sample_expenses.csv` — **Sample data file** so you can try the tool right away.
- `test_expenses.py` — **Automated unit tests** verifying calculations, filtering, and error handling.

---

## Requirements

- **Python 3.10 or newer**
- No external libraries or `pip install` needed (uses only Python's built-in standard library).

---

## Input CSV File Format & Conditions

Your input file must be a **`.csv` file saved with UTF-8 encoding** and must follow these rules:

1. **Required columns (headers must be unique):**
   - `date` — Must be a real calendar date in `YYYY-MM-DD` format (for example, `2026-01-15`).
   - `category` — Cannot be empty. Extra spaces and upper/lowercase differences are automatically combined (for example, `"Groceries"` and `" groceries "` are added together as `groceries`).
   - `amount` — Must be a plain positive number greater than `0`, with up to 12 digits before the decimal point and up to 2 decimal places (for example, `42.50` or `15`). Do **not** include currency symbols like `$` or commas like `1,000`.
2. **Optional extra columns:**
   - You can include extra columns such as `description` (like in `sample_expenses.csv`); they are allowed and safely ignored during calculations.
3. **Row consistency:**
   - Every row must have the same number of columns as the header row.

### Example CSV (`sample_expenses.csv`)

```csv
date,category,amount,description
2026-01-03,Groceries,42.50,Weekly shop
2026-01-06,Transport,15.00,Train fare
2026-01-08,groceries,18.25,Vegetables and bread
2026-01-12,Dining,12.75,Lunch
2026-02-02,Groceries,23.40,Weekly shop
```

---

## How to Use

### Option 1: Beginner-Friendly Interactive Menu (Recommended)

Open a terminal in this folder and run:

```powershell
python menu.py
```

You will see a numbered menu:

1. **Full summary** — Shows total spending per category across all dates.
2. **Monthly summary** — Filters expenses to a single month (`YYYY-MM`, e.g. `2026-01`).
3. **Date range summary** — Prompts for a start date and end date (`YYYY-MM-DD`, or press Enter to leave either side open).
4. **Category summary** — Shows spending only for the category or categories you enter (for example, `Groceries, Dining`), with an optional date range.
5. **Combine ALL CSV files in this folder** — Automatically adds up every `.csv` file in the current directory.

When selecting files, you can type:
- A file number from the displayed list (for example, `1` or `1, 2`)
- One or more filenames separated by commas (for example, `jan.csv, feb.csv`)
- `all` to include every `.csv` file in the folder
- Press **Enter** to use `sample_expenses.csv` (when present)

---

### Option 2: Command-Line Mode (One-Line Commands)

You can also pass files and filters directly to `expenses.py` (or `menu.py`):

- **Summarize one file:**
  ```powershell
  python expenses.py sample_expenses.csv
  ```
- **Combine multiple files:**
  ```powershell
  python expenses.py jan.csv feb.csv
  ```
- **Filter by month:**
  ```powershell
  python expenses.py sample_expenses.csv --month 2026-01
  ```
- **Filter by date range:**
  ```powershell
  python expenses.py sample_expenses.csv --from 2026-01-01 --to 2026-01-31
  ```
- **Filter by specific categories:**
  ```powershell
  python expenses.py sample_expenses.csv --category "Groceries, Dining"
  ```

---

## Running Tests

To verify everything is working properly:

```powershell
python -m unittest -v test_expenses.py
```
