
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "grc_database.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def analyze_gaps(connection, organization):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.control_id,
            c.title,
            c.domain,
            a.status,
            a.finding
        FROM controls c
        LEFT JOIN assessments a
            ON c.control_id = a.control_id
            AND a.organization = ?
        ORDER BY c.control_id
    """, (organization,))

    rows = cursor.fetchall()

    if not rows:
        print("No controls found.")
        return

    compliant = 0
    partially_compliant = 0
    non_compliant = 0
    not_assessed = 0
    not_applicable = 0

    print(f"\n========== GAP ANALYSIS: {organization} ==========")

    for control_id, title, domain, status, finding in rows:

        if status is None or status == "NOT_ASSESSED":
            status = "NOT_ASSESSED"
            not_assessed += 1
        elif status == "COMPLIANT":
            compliant += 1
        elif status == "PARTIALLY_COMPLIANT":
            partially_compliant += 1
        elif status == "NON_COMPLIANT":
            non_compliant += 1
        elif status == "NOT_APPLICABLE":
            not_applicable += 1

        print(f"\n{control_id} - {title}")
        print(f"Domain  : {domain}")
        print(f"Status  : {status}")
        print(f"Finding : {finding or 'No finding recorded'}")

        if status == "NON_COMPLIANT":
            print("Gap     : Control not implemented.")
        elif status == "PARTIALLY_COMPLIANT":
            print("Gap     : Control partially implemented.")
        elif status == "NOT_ASSESSED":
            print("Gap     : Assessment required.")
        elif status == "COMPLIANT":
            print("Gap     : No identified gap.")
        elif status == "NOT_APPLICABLE":
            print("Gap     : Excluded from this assessment.")

    evaluated = compliant + partially_compliant + non_compliant

    score = (
        compliant / evaluated * 100
        if evaluated > 0
        else 0
    )

    print("\n========== SUMMARY ==========")
    print(f"Compliant            : {compliant}")
    print(f"Partially compliant  : {partially_compliant}")
    print(f"Non-compliant        : {non_compliant}")
    print(f"Not assessed         : {not_assessed}")
    print(f"Not applicable       : {not_applicable}")
    print(f"Evaluated controls   : {evaluated}")
    print(f"Compliance score     : {score:.2f}%")

    return {
        "compliant": compliant,
        "partially_compliant": partially_compliant,
        "non_compliant": non_compliant,
        "not_assessed": not_assessed,
        "not_applicable": not_applicable,
        "evaluated": evaluated,
        "score": score
    }


def main():
    connection = get_connection()

    try:
        organization = input("Organization name: ").strip()

        if not organization:
            print("Organization name cannot be empty.")
            return

        analyze_gaps(connection, organization)

    except sqlite3.Error as error:
        print(f"Database error: {error}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
