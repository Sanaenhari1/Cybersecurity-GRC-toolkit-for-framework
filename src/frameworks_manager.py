
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "database" / "grc_database.db"
CSV_PATH = BASE_DIR / "data" / "frameworks.csv"


def import_frameworks():
    """Import frameworks from CSV into SQLite."""

    if not DATABASE_PATH.exists():
        raise FileNotFoundError("Database not found.")

    if not CSV_PATH.exists():
        raise FileNotFoundError("Framework CSV file not found.")

    with open(CSV_PATH, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")

        required_columns = {"name", "version", "description"}

        if not reader.fieldnames or not required_columns.issubset(
            reader.fieldnames
        ):
            raise ValueError("CSV file has missing or invalid columns.")

        frameworks = []

        for row in reader:
            name = row["name"].strip()
            version = row["version"].strip()
            description = row["description"].strip()

            if not name or not version:
                raise ValueError("Framework name or version is missing.")

            frameworks.append((name, version, description))

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executemany(
            """
            INSERT INTO frameworks (name, version, description)
            VALUES (?, ?, ?)
            ON CONFLICT(name, version) DO UPDATE SET
                description = excluded.description
            """,
            frameworks,
        )

        connection.commit()

        print(f"{len(frameworks)} frameworks imported successfully.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def list_frameworks():
    """Display all registered frameworks."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.execute(
            """
            SELECT framework_id, name, version
            FROM frameworks
            ORDER BY framework_id
            """
        )

        print("\n--- Framework catalogue ---")

        for framework_id, name, version in cursor.fetchall():
            print(f"{framework_id} | {name} | Version {version}")

    finally:
        connection.close()


if __name__ == "__main__":
    import_frameworks()
    list_frameworks()

