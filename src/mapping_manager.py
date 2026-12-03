
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "database" / "grc_database.db"
FRAMEWORKS_PATH = BASE_DIR / "data" / "frameworks.csv"
MAPPINGS_PATH = BASE_DIR / "mappings" / "framework_mappings.csv"


def read_csv(path, required_columns):
    """Read and validate a semicolon-separated CSV file."""

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")

        if not reader.fieldnames:
            raise ValueError(f"CSV file is empty: {path}")

        reader.fieldnames = [
            name.strip() if name else name
            for name in reader.fieldnames
        ]

        if not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                f"Invalid columns in {path.name}: {reader.fieldnames}"
            )

        rows = []

        for row in reader:
            cleaned_row = {
                key.strip(): value.strip() if value else ""
                for key, value in row.items()
                if key is not None
            }

            if any(cleaned_row.values()):
                rows.append(cleaned_row)

        return rows


def import_frameworks(connection):
    """Import security frameworks into SQLite."""

    required = {"name", "version", "description"}
    rows = read_csv(FRAMEWORKS_PATH, required)

    for row in rows:
        if not row["name"] or not row["version"]:
            raise ValueError("Framework name and version are required.")

    connection.executemany(
        """
        INSERT INTO frameworks (name, version, description)
        VALUES (?, ?, ?)
        ON CONFLICT(name, version) DO UPDATE SET
            description = excluded.description
        """,
        [
            (row["name"], row["version"], row["description"])
            for row in rows
        ],
    )

    print(f"{len(rows)} frameworks imported.")


def import_mappings(connection):
    """Import control-to-framework mappings."""

    required = {
        "control_id",
        "framework_name",
        "framework_version",
        "requirement_ref",
        "justification",
    }

    rows = read_csv(MAPPINGS_PATH, required)

    mappings = []

    for row in rows:
        if not all([
            row["control_id"],
            row["framework_name"],
            row["framework_version"],
            row["requirement_ref"],
        ]):
            raise ValueError("A mapping contains an empty required field.")

        framework = connection.execute(
            """
            SELECT framework_id
            FROM frameworks
            WHERE name = ? AND version = ?
            """,
            (row["framework_name"], row["framework_version"]),
        ).fetchone()

        if framework is None:
            raise ValueError(
                f"Unknown framework: {row['framework_name']} "
                f"{row['framework_version']}"
            )

        mappings.append((
            row["control_id"],
            framework[0],
            row["requirement_ref"],
            row["justification"],
        ))

    connection.executemany(
        """
        INSERT INTO mappings (
            control_id,
            framework_id,
            requirement_ref,
            justification
        )
        VALUES (?, ?, ?, ?)
        ON CONFLICT(control_id, framework_id, requirement_ref)
        DO UPDATE SET
            justification = excluded.justification
        """,
        mappings,
    )

    print(f"{len(mappings)} mappings imported.")


def list_mappings(connection):
    """Display mappings with their control and framework names."""

    cursor = connection.execute(
        """
        SELECT
            c.control_id,
            c.title,
            f.name,
            f.version,
            m.requirement_ref
        FROM mappings AS m
        JOIN controls AS c
            ON c.control_id = m.control_id
        JOIN frameworks AS f
            ON f.framework_id = m.framework_id
        ORDER BY c.control_id, f.name
        """
    )

    print("\n--- Framework mappings ---")

    for control_id, title, framework, version, requirement in cursor.fetchall():
        print(
            f"{control_id} | {title} | "
            f"{framework} {version} | {requirement}"
        )


def main():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run src/init_db.py first."
        )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        import_frameworks(connection)
        import_mappings(connection)

        connection.commit()
        list_mappings(connection)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()
