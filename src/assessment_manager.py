
import sqlite3
from pathlib import Path
from datetime import date


# Chemin vers la base de données
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "grc_database.db"

# Statuts autorisés par notre application
VALID_STATUSES = [
    "COMPLIANT",
    "PARTIALLY_COMPLIANT",
    "NON_COMPLIANT",
    "NOT_ASSESSED",
    "NOT_APPLICABLE"
]


def get_connection():
    """Ouvre une connexion à la base de données."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def list_controls(connection):
    """Affiche les contrôles disponibles."""
    cursor = connection.cursor()

    cursor.execute("""
        SELECT control_id, title, domain
        FROM controls
        ORDER BY control_id
    """)

    controls = cursor.fetchall()

    print("\n--- Available Security Controls ---")

    for control in controls:
        print(f"{control[0]} | {control[1]} | {control[2]}")

    return controls


def save_assessment(
    connection,
    control_id,
    organization,
    status,
    finding,
    assessed_by,
    assessment_date
):
    """Crée ou met à jour une évaluation."""

    if status not in VALID_STATUSES:
        raise ValueError("Invalid assessment status.")

    if not organization.strip():
        raise ValueError("Organization cannot be empty.")

    if not assessed_by.strip():
        raise ValueError("Assessor name cannot be empty.")

    # Vérifier que la date respecte le format YYYY-MM-DD
    date.fromisoformat(assessment_date)

    cursor = connection.cursor()

    # Vérifier que le contrôle existe
    cursor.execute(
        "SELECT control_id FROM controls WHERE control_id = ?",
        (control_id,)
    )

    if cursor.fetchone() is None:
        raise ValueError(f"Unknown control: {control_id}")

    # Rechercher une évaluation existante pour cette organisation
    # et ce contrôle.
    cursor.execute("""
        SELECT assessment_id
        FROM assessments
        WHERE control_id = ? AND organization = ?
        ORDER BY assessment_date DESC, assessment_id DESC
        LIMIT 1
    """, (control_id, organization))

    existing = cursor.fetchone()

    if existing:
        assessment_id = existing[0]

        cursor.execute("""
            UPDATE assessments
            SET status = ?,
                finding = ?,
                assessed_by = ?,
                assessment_date = ?
            WHERE assessment_id = ?
        """, (
            status,
            finding,
            assessed_by,
            assessment_date,
            assessment_id
        ))

        print(f"\nAssessment {assessment_id} updated successfully.")

    else:
        cursor.execute("""
            INSERT INTO assessments (
                control_id,
                organization,
                status,
                finding,
                assessed_by,
                assessment_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            control_id,
            organization,
            status,
            finding,
            assessed_by,
            assessment_date
        ))

        assessment_id = cursor.lastrowid
        print(f"\nAssessment {assessment_id} created successfully.")

    connection.commit()
    return assessment_id


def add_evidence(connection, assessment_id, description, file_reference):
    """Ajoute une preuve à une évaluation."""

    if not description.strip():
        raise ValueError("Evidence description cannot be empty.")

    if not file_reference.strip():
        raise ValueError("Evidence reference cannot be empty.")

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO evidences (
            assessment_id,
            description,
            file_reference,
            collection_date
        )
        VALUES (?, ?, ?, ?)
    """, (
        assessment_id,
        description,
        file_reference,
        date.today().isoformat()
    ))

    connection.commit()

    print("Evidence added successfully.")


def list_assessments(connection, organization):
    """Affiche les évaluations d'une organisation."""

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            a.assessment_id,
            a.organization,
            c.control_id,
            c.title,
            a.status,
            a.finding,
            a.assessed_by,
            a.assessment_date
        FROM assessments a
        JOIN controls c ON a.control_id = c.control_id
        WHERE a.organization = ?
        ORDER BY c.control_id
    """, (organization,))

    assessments = cursor.fetchall()

    print(f"\n--- Assessments for {organization} ---")

    if not assessments:
        print("No assessment found.")
        return

    for item in assessments:
        print(f"""
Assessment ID : {item[0]}
Organization  : {item[1]}
Control       : {item[2]} - {item[3]}
Status        : {item[4]}
Finding       : {item[5]}
Assessed by   : {item[6]}
Date          : {item[7]}
------------------------------
""")


def main():
    connection = get_connection()

    try:
        print("===================================")
        print("       CyberGRC Assessment")
        print("===================================")

        list_controls(connection)

        organization = input("\nOrganization name: ").strip()
        control_id = input("Control ID: ").strip()

        print("\nAvailable statuses:")
        for status in VALID_STATUSES:
            print(f"- {status}")

        status = input("\nAssessment status: ").strip().upper()
        finding = input("Assessment finding: ").strip()
        assessed_by = input("Assessed by: ").strip()

        assessment_date = input(
            "Assessment date (YYYY-MM-DD): "
        ).strip()

        assessment_id = save_assessment(
            connection,
            control_id,
            organization,
            status,
            finding,
            assessed_by,
            assessment_date
        )

        add_evidence_choice = input(
            "\nDo you want to add evidence? (yes/no): "
        ).strip().lower()

        if add_evidence_choice == "yes":
            description = input("Evidence description: ").strip()
            file_reference = input(
                "Evidence file reference: "
            ).strip()

            add_evidence(
                connection,
                assessment_id,
                description,
                file_reference
            )

        list_assessments(connection, organization)

    except (ValueError, sqlite3.Error) as error:
        connection.rollback()
        print(f"\nError: {error}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
