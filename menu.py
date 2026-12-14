import subprocess
import sys
from pathlib import Path


def ask_csv_file():
    """Ask the user for a CSV filename until an existing file is entered."""
    while True:
        filename = input("\nEnter CSV filename (e.g. sample_expenses.csv): ").strip()
        if Path(filename).is_file():
            return filename
        print(f"File '{filename}' not found. Please try again.")


def run_report(csv_file, month=None):
    """Run expenses.py with the chosen CSV file and optional month."""
    command = [sys.executable, "expenses.py", csv_file]
    if month:
        command.extend(["--month", month])

    print("\n--- Report ---")
    subprocess.run(command)
    print("--------------")


def main():
    print("=== Expense Reporter Menu ===")
    csv_file = ask_csv_file()

    while True:
        print(f"\nCurrent file: {csv_file}")
        print("1. Show report for one month")
        print("2. Show overall report (all dates)")
        print("3. Run automated tests")
        print("4. Switch CSV file")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            month = input("Enter month (YYYY-MM, e.g. 2026-01): ").strip()
            run_report(csv_file, month=month)
        elif choice == "2":
            run_report(csv_file)
        elif choice == "3":
            print("\n--- Running Tests ---")
            subprocess.run([sys.executable, "-m", "unittest", "-v"])
            print("---------------------")
        elif choice == "4":
            csv_file = ask_csv_file()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()