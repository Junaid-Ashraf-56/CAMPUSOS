import sys
from pathlib import Path

# Ensure backend root is on sys.path when invoked via `python scripts/seed_database.py`
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database.db import SessionLocal
from app.database.seed import seed_all


def main() -> None:
    with SessionLocal() as db:
        summary = seed_all(db)
        if summary.get("skipped"):
            print("Database already seeded — skipping.")
        else:
            print(f"CampusOS seed complete: {summary}")


if __name__ == "__main__":
    main()
