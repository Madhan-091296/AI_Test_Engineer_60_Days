"""Run SQL against ShopEasy's database and print the result as a table.

    python query.py "SELECT name, price FROM products ORDER BY price DESC LIMIT 3"
    python query.py --file practice.sql          # every query in the file, one after another
    python query.py --db path/to/shop.db "..."   # another database file

The database is opened read-only, so practise freely: nothing can be broken.
"""
import argparse
import sys
from pathlib import Path

from db import Db

DEFAULT_DB = Path(__file__).resolve().parents[2] / "shopeasy-app" / "shopeasy.db"


def show(db: Db, sql: str) -> None:
    print(f"\nsql> {sql.strip()}")
    try:
        rows = db.all(sql)
    except Exception as error:                     # show SQL mistakes instead of crashing
        print(f"ERROR: {error}")
        return
    if not rows:
        print("(no rows)")
        return
    columns = list(rows[0])
    widths = [max(len(str(c)), *(len(str(r[c])) for r in rows)) for c in columns]
    print(" | ".join(str(c).ljust(w) for c, w in zip(columns, widths)))
    print("-+-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(str(r[c]).ljust(w) for c, w in zip(columns, widths)))
    print(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sql", nargs="?")
    parser.add_argument("--file")
    parser.add_argument("--db", default=str(DEFAULT_DB))
    args = parser.parse_args()
    if not Path(args.db).exists():
        sys.exit(f"No database at {args.db}. Start ShopEasy once: python -m shopeasy_app --reset")
    db = Db(Path(args.db))
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
        lines = [line for line in text.splitlines() if not line.strip().startswith("--")]
        for statement in "\n".join(lines).split(";"):
            if statement.strip():
                show(db, statement)
    elif args.sql:
        show(db, args.sql)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
