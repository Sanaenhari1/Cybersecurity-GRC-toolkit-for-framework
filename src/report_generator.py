
import sqlite3
import re
from pathlib import Path
from datetime import date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "grc_database.db"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# --------------------------------------------------
# 3. RISK CALCULATION
# --------------------------------------------------

def calculate_risk(likelihood, impact):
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


# --------------------------------------------------
# 4. DATA COLLECTION
# --------------------------------------------------

def get_assessments(connection, organization):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.control_id,
            c.title,
            c.domain,
            a.status,
            a.finding,
            a.assessed_by,
            a.assessment_date
        FROM controls c
        LEFT JOIN assessments a
            ON c.control_id = a.control_id
            AND a.organization = ?
        ORDER BY c.control_id
    """, (organization,))

    return cursor.fetchall()


def get_frameworks(connection):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            f.name,
            f.version,
            COUNT(DISTINCT m.mapping_id)
        FROM frameworks f
        LEFT JOIN mappings m
            ON f.framework_id = m.framework_id
        GROUP BY f.framework_id, f.name, f.version
        ORDER BY f.name
    """)

    return cursor.fetchall()


def get_risks(connection, organization):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            r.risk_id,
            c.control_id,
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

    return cursor.fetchall()


def get_remediation_actions(connection, organization):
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
        JOIN risks r
            ON ra.risk_id = r.risk_id
        JOIN assessments a
            ON r.assessment_id = a.assessment_id
        JOIN controls c
            ON a.control_id = c.control_id
        WHERE a.organization = ?
        ORDER BY ra.due_date
    """, (organization,))

    return cursor.fetchall()


# --------------------------------------------------
# 5. REPORT STATISTICS
# --------------------------------------------------

def calculate_statistics(assessments):
    statistics = {
        "COMPLIANT": 0,
        "PARTIALLY_COMPLIANT": 0,
        "NON_COMPLIANT": 0,
        "NOT_ASSESSED": 0,
        "NOT_APPLICABLE": 0
    }

    for assessment in assessments:
        status = assessment[3]

        if status is None:
            status = "NOT_ASSESSED"

        if status in statistics:
            statistics[status] += 1

    evaluated = (
        statistics["COMPLIANT"]
        + statistics["PARTIALLY_COMPLIANT"]
        + statistics["NON_COMPLIANT"]
    )

    score = (
        statistics["COMPLIANT"] / evaluated * 100
        if evaluated > 0
        else 0
    )

    return statistics, evaluated, score


# --------------------------------------------------
# 6. PDF STYLES
# --------------------------------------------------

def create_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=21,
        leading=26,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=12
    ))

    styles.add(ParagraphStyle(
        name="SectionTitle",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11
    ))

    styles.add(ParagraphStyle(
        name="CellText",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9,
        wordWrap="CJK"
    ))

    return styles


def make_table(data, column_widths=None):
    table = Table(
        data,
        colWidths=column_widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F2F5F9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    return table


def cell(value, styles):
    """Convertit une valeur en texte PDF sécurisé."""
    if value is None or value == "":
        value = "-"

    return Paragraph(
        escape(str(value)),
        styles["CellText"]
    )


# --------------------------------------------------
# 7. PDF PAGE FOOTER
# --------------------------------------------------

def add_page_number(canvas, document):
    canvas.saveState()

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)

    canvas.drawString(
        2 * cm,
        1 * cm,
        "CyberGRC - Security Assessment Report"
    )

    canvas.drawRightString(
        19 * cm,
        1 * cm,
        f"Page {document.page}"
    )

    canvas.restoreState()


# --------------------------------------------------
# 8. REPORT GENERATION
# --------------------------------------------------

def generate_report(organization):

    connection = get_connection()

    try:
        assessments = get_assessments(
            connection,
            organization
        )

        if not assessments:
            print("No controls found in the database.")
            return None

        frameworks = get_frameworks(connection)
        risks = get_risks(connection, organization)
        actions = get_remediation_actions(
            connection,
            organization
        )

    finally:
        connection.close()

    statistics, evaluated, score = calculate_statistics(
        assessments
    )

    safe_name = re.sub(
        r"[^A-Za-z0-9_-]+",
        "_",
        organization
    ).strip("_")

    if not safe_name:
        safe_name = "organization"

    output_path = REPORT_DIR / f"{safe_name}_grc_report.pdf"

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.8 * cm
    )

    styles = create_styles()
    story = []

    # Title
    story.append(Paragraph(
        "CyberGRC",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "SECURITY ASSESSMENT REPORT",
        styles["Heading2"]
    ))

    story.append(Spacer(1, 10))

    # General information
    story.append(Paragraph(
        "1. General Information",
        styles["SectionTitle"]
    ))

    general_data = [
        ["Organization", organization],
        ["Report date", date.today().isoformat()],
        ["Total controls", str(len(assessments))],
        ["Evaluated controls", str(evaluated)]
    ]

    story.append(make_table(general_data, [5 * cm, 11 * cm]))
    story.append(Spacer(1, 12))

    # Executive summary
    story.append(Paragraph(
        "2. Executive Summary",
        styles["SectionTitle"]
    ))

    summary_data = [
        ["Metric", "Result"],
        ["Compliant", str(statistics["COMPLIANT"])],
        ["Partially compliant",
         str(statistics["PARTIALLY_COMPLIANT"])],
        ["Non-compliant",
         str(statistics["NON_COMPLIANT"])],
        ["Not assessed", str(statistics["NOT_ASSESSED"])],
        ["Not applicable",
         str(statistics["NOT_APPLICABLE"])],
        ["Compliance score", f"{score:.2f}%"]
    ]

    story.append(make_table(summary_data, [9 * cm, 7 * cm]))

    story.append(Paragraph(
        "The compliance score represents the proportion of "
        "fully compliant controls among assessed controls. "
        "It is an indicative project metric, not a certification.",
        styles["SmallText"]
    ))

    # Frameworks
    story.append(Paragraph(
        "3. Framework Mapping",
        styles["SectionTitle"]
    ))

    framework_data = [
        ["Framework", "Version", "Mappings"]
    ]

    for framework in frameworks:
        framework_data.append([
            cell(framework[0], styles),
            cell(framework[1], styles),
            str(framework[2])
        ])

    story.append(make_table(
        framework_data,
        [7 * cm, 3 * cm, 6 * cm]
    ))

    # Gap analysis
    story.append(Paragraph(
        "4. Gap Analysis",
        styles["SectionTitle"]
    ))

    gap_data = [[
        "Control",
        "Title",
        "Status",
        "Finding"
    ]]

    for item in assessments:
        status = item[3] or "NOT_ASSESSED"

        gap_data.append([
            cell(item[0], styles),
            cell(item[1], styles),
            cell(status, styles),
            cell(item[4], styles)
        ])

    story.append(make_table(
        gap_data,
        [2.2 * cm, 4.3 * cm, 3.3 * cm, 6.2 * cm]
    ))

    # Risk analysis
    story.append(Paragraph(
        "5. Risk Analysis",
        styles["SectionTitle"]
    ))

    risk_data = [[
        "Risk ID",
        "Control",
        "Description",
        "Likelihood",
        "Impact",
        "Score",
        "Level"
    ]]

    for risk in risks:
        risk_id, control_id, description, likelihood, impact = risk
        score_value, level = calculate_risk(
            likelihood,
            impact
        )

        risk_data.append([
            str(risk_id),
            cell(control_id, styles),
            cell(description, styles),
            str(likelihood),
            str(impact),
            str(score_value),
            level
        ])

    if not risks:
        risk_data.append([
            "-", "-", "No risk registered",
            "-", "-", "-", "-"
        ])

    story.append(make_table(
        risk_data,
        [
            1.1 * cm,
            1.8 * cm,
            5.1 * cm,
            1.5 * cm,
            1.2 * cm,
            1.2 * cm,
            2.1 * cm
        ]
    ))

    # Remediation plan
    story.append(Paragraph(
        "6. Remediation Plan",
        styles["SectionTitle"]
    ))

    action_data = [[
        "Action ID",
        "Risk ID",
        "Control",
        "Description",
        "Owner",
        "Due date",
        "Status"
    ]]

    for action in actions:
        action_data.append([
            str(action[0]),
            str(action[1]),
            cell(action[2], styles),
            cell(action[3], styles),
            cell(action[4], styles),
            str(action[5]),
            str(action[6])
        ])

    if not actions:
        action_data.append([
            "-", "-", "-", "No remediation action registered",
            "-", "-", "-"
        ])

    story.append(make_table(
        action_data,
        [
            1.1 * cm,
            1.1 * cm,
            1.6 * cm,
            4.5 * cm,
            2.2 * cm,
            2.0 * cm,
            1.5 * cm
        ]
    ))

    # Disclaimer
    story.append(Spacer(1, 14))

    story.append(Paragraph(
        "Disclaimer: This report is generated from the information "
        "stored in the CyberGRC database. Framework mappings and "
        "compliance scores are indicative and do not constitute "
        "an official certification or legal compliance opinion.",
        styles["SmallText"]
    ))

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    print("\nReport generated successfully!")
    print(f"Organization : {organization}")
    print(f"Output file  : {output_path}")

    return output_path


# --------------------------------------------------
# 9. MAIN PROGRAM
# --------------------------------------------------

def main():
    print("===================================")
    print("     CyberGRC Report Generator")
    print("===================================")

    organization = input(
        "\nOrganization name: "
    ).strip()

    if not organization:
        print("Organization name cannot be empty.")
        return

    try:
        generate_report(organization)

    except (sqlite3.Error, OSError, ValueError) as error:
        print(f"\nError generating report: {error}")


if __name__ == "__main__":
    main()
