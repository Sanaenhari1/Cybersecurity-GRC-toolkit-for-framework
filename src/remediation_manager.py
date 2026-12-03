
import sqlite3
from pathlib import Path
from datetime import date


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "grc_database.db"

VALID_STATUSES = [
    "OPEN",
    "IN_PROGRESS",
    "COMPLETED",
    "CANCELLED"
]


def get_connection():
    """Ouvre une connexion à la base de données."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def list_risks(connection, organization):
    """Affiche les risques associés à une organisation."""

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            r.risk_id,
            c.control_id,
            c.title,
            r.description,
            r.likelihood,
            r.impact
        FROM risks r
        JOIN assessments a
            ON r.assessment_id = a.assessment_id
        JOIN controls c
            ON a.control_id = c.control_id
        WHERE a.organization = ?
        ORDER BY r.risk_id
    """, (organization,))

    risks = cursor.fetchall()

    print(f"\n--- Risks for {organization} ---")

    if not risks:
        print("No risk found. Register a risk before creating an action.")
        return []

    for risk in risks:
        score = risk[4] * risk[5]

        print(f"""
Risk ID     : {risk[0]}
Control     : {risk[1]} - {risk[2]}
Description : {risk[3]}
Likelihood  : {risk[4]}/5
Impact      : {risk[5]}/5
Score       : {score}/25
------------------------------
""")

    return risks


def add_remediation_action(
    connection,
    risk_id,
    description,
    owner,
    due_date
):
    """Ajoute une action corrective à un risque."""

    if not description.strip():
        raise ValueError("Action description cannot be empty.")

    if not owner.strip():
        raise ValueError("Action owner cannot be empty.")

    # Vérifier le format de la date YYYY-MM-DD
    date.fromisoformat(due_date)

    cursor = connection.cursor()

    # Vérifier que le risque existe
    cursor.execute("""
        SELECT risk_id
        FROM risks
        WHERE risk_id = ?
    """, (risk_id,))

    if cursor.fetchone() is None:
        raise ValueError(f"Risk {risk_id} does not exist.")

    cursor.execute("""
        INSERT INTO remediation_actions (
            risk_id,
            description,
            owner,
            due_date,
            status
        )
        VALUES (?, ?, ?, ?, 'OPEN')
    """, (
        risk_id,
        description,
        owner,
        due_date
    ))

    action_id = cursor.lastrowid
    connection.commit()

    print("\nRemediation action created successfully.")
    print(f"Action ID : {action_id}")
    print("Status    : OPEN")

    return action_id


def update_action_status(connection, action_id, new_status, organization):
    """Met à jour le statut d'une action."""

    new_status = new_status.upper()

    if new_status not in VALID_STATUSES:
        raise ValueError(
            f"Invalid status. Allowed values: {VALID_STATUSES}"
        )

    cursor = connection.cursor()

    # Vérifier que l'action appartient à l'organisation
    cursor.execute("""
        SELECT ra.action_id
        FROM remediation_actions ra
        JOIN risks r ON ra.risk_id = r.risk_id
        JOIN assessments a ON r.assessment_id = a.assessment_id
        WHERE ra.action_id = ?
          AND a.organization = ?
    """, (action_id, organization))

    if cursor.fetchone() is None:
        raise ValueError(
            "Action not found for this organization."
        )

    cursor.execute("""
        UPDATE remediation_actions
        SET status = ?
        WHERE action_id = ?
    """, (new_status, action_id))

    connection.commit()

    print(f"\nAction {action_id} updated to {new_status}.")


def list_remediation_actions(connection, organization):
    """Affiche les actions correctives d'une organisation."""

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            ra.action_id,
            r.risk_id,
            c.control_id,
            ra.description,
            ra.owner,
            ra.due_date,
            ra.status
        FROM remediation_actions ra
        JOIN risks r ON ra.risk_id = r.risk_id
        JOIN assessments a ON r.assessment_id = a.assessment_id
        JOIN controls c ON a.control_id = c.control_id
        WHERE a.organization = ?
        ORDER BY ra.due_date
    """, (organization,))

    actions = cursor.fetchall()

    print(f"\n========== REMEDIATION PLAN: {organization} ==========")

    if not actions:
        print("No remediation action found.")
        return

    for action in actions:
        print(f"""
Action ID   : {action[0]}
Risk ID     : {action[1]}
Control     : {action[2]}
Description : {action[3]}
Owner       : {action[4]}
Due date    : {action[5]}
Status      : {action[6]}
----------------------------------------
""")


def main():
    connection = get_connection()

    try:
        print("===================================")
        print("     CyberGRC Remediation Plan")
        print("===================================")

        organization = input(
            "\nOrganization name: "
        ).strip()

        if not organization:
            raise ValueError("Organization cannot be empty.")

        while True:
            print("""
Choose an operation:

1. List risks
2. Create remediation action
3. Update action status
4. List remediation actions
5. Exit
""")

            choice = input("Your choice: ").strip()

            if choice == "1":
                list_risks(connection, organization)

            elif choice == "2":
                risks = list_risks(connection, organization)

                if not risks:
                    continue

                risk_id = int(input("Risk ID: ").strip())
                description = input(
                    "Remediation action description: "
                ).strip()
                owner = input("Action owner: ").strip()
                due_date = input(
                    "Due date (YYYY-MM-DD): "
                ).strip()

                add_remediation_action(
                    connection,
                    risk_id,
                    description,
                    owner,
                    due_date
                )

            elif choice == "3":
                list_remediation_actions(connection, organization)

                action_id = int(
                    input("Action ID: ").strip()
                )

                print("\nAvailable statuses:")
                for status in VALID_STATUSES:
                    print(f"- {status}")

                new_status = input(
                    "New status: "
                ).strip()

                update_action_status(
                    connection,
                    action_id,
                    new_status,
                    organization
                )

            elif choice == "4":
                list_remediation_actions(
                    connection,
                    organization
                )

            elif choice == "5":
                print("Exiting Remediation Manager.")
                break

            else:
                print("Invalid choice. Please select 1 to 5.")

    except (ValueError, sqlite3.Error) as error:
        connection.rollback()
        print(f"\nError: {error}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
