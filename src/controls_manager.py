
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "database" / "grc_database.db"
CSV_PATH = BASE_DIR / "data" / "controls.csv"


def import_controls():
    """Import controls from CSV into the SQLite database."""

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run src/init_db.py first."
        )

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            "Control catalogue CSV file not found."
        )

    with open(CSV_PATH, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")

        required_columns = {
            "control_id",
            "title",
            "domain",
            "description",
            "objective",
            "recommendation",
        }

        if not reader.fieldnames or not required_columns.issubset(
            reader.fieldnames
        ):
            raise ValueError("CSV file has missing or invalid columns.")

        controls = []
        seen_ids = set()

        for row in reader:
            control_id = row["control_id"].strip()

            if not control_id or not row["title"].strip():
                raise ValueError("A control has a missing ID or title.")

            if control_id in seen_ids:
                raise ValueError(
                    f"Duplicate control ID: {control_id}"
                )

            seen_ids.add(control_id)
            controls.append((
                control_id,
                row["title"].strip(),
                row["domain"].strip(),
                row["description"].strip(),
                row["objective"].strip(),
                row["recommendation"].strip(),
            ))

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executemany(
            """
            INSERT INTO controls (
                control_id,
                title,
                domain,
                description,
                objective,
                recommendation
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(control_id) DO UPDATE SET
                title = excluded.title,
                domain = excluded.domain,
                description = excluded.description,
                objective = excluded.objective,
                recommendation = excluded.recommendation
            """,
            controls,
        )

        connection.commit()

        print(f"{len(controls)} controls imported successfully.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def list_controls():
    """Display all controls stored in the database."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.execute(
            """
            SELECT control_id, title, domain
            FROM controls
            ORDER BY control_id
            """
        )

        for control_id, title, domain in cursor.fetchall():
            print(f"{control_id} | {title} | {domain}")

    finally:
        connection.close()


if __name__ == "__main__":
    import_controls()
    print("\n--- Control catalogue ---")
    list_controls()
