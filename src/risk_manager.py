
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "grc_database.db"


def get_connection():
    """Ouvre la connexion à la base de données."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def calculate_risk(likelihood, impact):
    """Calcule le score et le niveau du risque."""

    if not 1 <= likelihood <= 5:
        raise ValueError("Likelihood must be between 1 and 5.")

    if not 1 <= impact <= 5:
        raise ValueError("Impact must be between 1 and 5.")

    score = likelihood * impact

    if score <= 4:
        level = "LOW"
    elif score <= 9:
        level = "MEDIUM"
    elif score <= 16:
        level = "HIGH"
    else:
        level = "CRITICAL"

    return score, level


def list_assessments_with_gaps(connection, organization):
    """Affiche les évaluations présentant des écarts."""

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            a.assessment_id,
            c.control_id,
            c.title,
            a.status,
            a.finding
        FROM assessments a
        JOIN controls c ON a.control_id = c.control_id
        WHERE a.organization = ?
          AND a.status IN (
              'PARTIALLY_COMPLIANT',
              'NON_COMPLIANT'
          )
        ORDER BY a.assessment_id
    """, (organization,))

    assessments = cursor.fetchall()

    print(f"\n--- Assessments with gaps: {organization} ---")

    if not assessments:
        print("No partially or non-compliant assessment found.")
        return []

    for item in assessments:
        print(f"""
Assessment ID : {item[0]}
Control       : {item[1]} - {item[2]}
Status        : {item[3]}
Finding       : {item[4]}
------------------------------
""")

    return assessments


def add_risk(
    connection,
    assessment_id,
    description,
    likelihood,
    impact
):
    """Enregistre un risque associé à une évaluation."""

    if not description.strip():
        raise ValueError("Risk description cannot be empty.")

    score, level = calculate_risk(likelihood, impact)

    cursor = connection.cursor()

    # Vérifier que l'évaluation existe
    cursor.execute("""
        SELECT assessment_id
        FROM assessments
        WHERE assessment_id = ?
    """, (assessment_id,))

    if cursor.fetchone() is None:
        raise ValueError(
            f"Assessment {assessment_id} does not exist."
        )

    cursor.execute("""
        INSERT INTO risks (
            assessment_id,
            description,
            likelihood,
            impact
        )
        VALUES (?, ?, ?, ?)
    """, (
        assessment_id,
        description,
        likelihood,
        impact
    ))

    connection.commit()

    risk_id = cursor.lastrowid

    print("\nRisk successfully registered.")
    print(f"Risk ID     : {risk_id}")
    print(f"Risk Score  : {score}/25")
    print(f"Risk Level  : {level}")

    return risk_id


def list_risks(connection, organization):
    """Affiche les risques d'une organisation."""

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            r.risk_id,
            c.control_id,
            c.title,
            r.description,
            r.likelihood,
            r.impact,
            a.status
        FROM risks r
        JOIN assessments a
            ON r.assessment_id = a.assessment_id
        JOIN controls c
            ON a.control_id = c.control_id
        WHERE a.organization = ?
    """, (organization,))

    risks = cursor.fetchall()

    # Calculer le score et trier du plus élevé au plus faible
    results = []

    for item in risks:
        risk_id = item[0]
        likelihood = item[4]
        impact = item[5]

        score, level = calculate_risk(likelihood, impact)

        results.append({
            "risk_id": risk_id,
            "control_id": item[1],
            "title": item[2],
            "description": item[3],
            "likelihood": likelihood,
            "impact": impact,
            "status": item[6],
            "score": score,
            "level": level
        })

    results.sort(
        key=lambda risk: risk["score"],
        reverse=True
    )

    print(f"\n========== RISK REGISTER: {organization} ==========")

    if not results:
        print("No risk registered.")
        return

    for risk in results:
        print(f"""
Risk ID      : {risk['risk_id']}
Control      : {risk['control_id']} - {risk['title']}
Description  : {risk['description']}
Assessment   : {risk['status']}
Likelihood   : {risk['likelihood']}/5
Impact       : {risk['impact']}/5
Risk Score   : {risk['score']}/25
Risk Level   : {risk['level']}
----------------------------------------
""")


def main():
    connection = get_connection()

    try:
        print("===================================")
        print("        CyberGRC Risk Analysis")
        print("===================================")

        organization = input(
            "\nOrganization name: "
        ).strip()

        if not organization:
            raise ValueError("Organization cannot be empty.")

        assessments = list_assessments_with_gaps(
            connection,
            organization
        )

        if assessments:
            choice = input(
                "\nDo you want to register a risk? (yes/no): "
            ).strip().lower()

            if choice == "yes":
                assessment_id = int(
                    input("Assessment ID: ").strip()
                )

                description = input(
                    "Risk description: "
                ).strip()

                likelihood = int(
                    input("Likelihood (1-5): ").strip()
                )

                impact = int(
                    input("Impact (1-5): ").strip()
                )

                add_risk(
                    connection,
                    assessment_id,
                    description,
                    likelihood,
                    impact
                )

        list_risks(connection, organization)

    except (ValueError, sqlite3.Error) as error:
        connection.rollback()
        print(f"\nError: {error}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
