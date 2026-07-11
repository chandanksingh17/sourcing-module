"""Entry point for the sourcing module: serve the API, peek at the db, or run tests."""

import subprocess
import sys

MENU = """
Sourcing Module
  1) Start FastAPI server
  2) Show recent rows from the db
  3) Run tests
"""


def serve() -> None:
    subprocess.run(
        [sys.executable, "-m", "uvicorn", "sourcing_module.api.main:app", "--reload"]
    )


def show_db_rows(limit: int = 10) -> None:
    from sourcing_module.db.supabase_client import TABLE_NAME, get_client

    rows = get_client().table(TABLE_NAME).select("*").limit(limit).execute().data
    if not rows:
        print("No rows found.")
        return

    columns = list(rows[0].keys())
    display_rows = []
    for row in rows:
        display_row = {}
        for col in columns:
            value = row.get(col)
            text = str(value) if value is not None else ""
            display_row[col] = text[:30] + "…" if len(text) > 30 else text
        display_rows.append(display_row)

    widths = {c: max(len(c), *(len(r[c]) for r in display_rows)) for c in columns}
    header = "  ".join(c.ljust(widths[c]) for c in columns)
    print(header)
    print("-" * len(header))
    for r in display_rows:
        print("  ".join(r[c].ljust(widths[c]) for c in columns))


def run_tests() -> None:
    subprocess.run([sys.executable, "-m", "pytest"])


def main() -> None:
    print(MENU)
    choice = input("Choose an option [1-3]: ").strip()

    actions = {"1": serve, "2": show_db_rows, "3": run_tests}
    action = actions.get(choice)
    if action is None:
        print("Invalid choice.")
        return
    action()


if __name__ == "__main__":
    main()
