
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


def safe_text(value):
    """Convert values into safe text for ReportLab."""
    if value is None:
        return "Not provided"

    if isinstance(value, (dict, list)):
        return str(value)

    # Standard PDF fonts may not support every Unicode character.
    return str(value).encode("latin-1", errors="replace").decode("latin-1")


def paragraph(value, style):
    return Paragraph(escape(safe_text(value)), style)


def add_section(story, title, styles):
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(escape(title), styles["Section"]))
    story.append(Spacer(1, 2 * mm))


def add_key_value(story, label, value, styles):
    story.append(
        Paragraph(
            f"<b>{escape(label)}:</b> {escape(safe_text(value))}",
            styles["BodyText"],
        )
    )
    story.append(Spacer(1, 2 * mm))


def add_list(story, items, styles, empty_message="None provided"):
    if not items:
        story.append(paragraph(empty_message, styles["BodyText"]))
        return

    for item in items:
        if isinstance(item, dict):
            text = " | ".join(
                f"{key}: {safe_text(value)}"
                for key, value in item.items()
            )
        else:
            text = safe_text(item)

        story.append(
            Paragraph(
                f"&bull; {escape(text)}",
                styles["BodyText"],
            )
        )
        story.append(Spacer(1, 1.5 * mm))


def add_table(story, headers, rows, styles):
    if not rows:
        story.append(
            paragraph("No data available.", styles["BodyText"])
        )
        return

    data = [
        [paragraph(header, styles["TableHeader"]) for header in headers]
    ]

    for row in rows:
        data.append([
            paragraph(value, styles["TableCell"])
            for value in row
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[None] * len(headers),
        hAlign="LEFT",
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F3F6FA")]),
        ])
    )

    story.append(table)
    story.append(Spacer(1, 3 * mm))


def generate_analysis_pdf(
    analysis_data: dict,
    request_id: int,
    version_number: int,
    created_at=None,
):
    """Generate a PDF containing all sections of the saved AI response."""

    if not isinstance(analysis_data, dict):
        raise ValueError("Analysis data must be a dictionary.")

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="BriefReady Project Analysis",
        author="BriefReady",
    )

    base_styles = getSampleStyleSheet()

    styles = {
        "Title": ParagraphStyle(
            "CustomTitle",
            parent=base_styles["Title"],
            fontSize=20,
            leading=25,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#263B5A"),
            spaceAfter=8 * mm,
        ),
        "Section": ParagraphStyle(
            "Section",
            parent=base_styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#263B5A"),
            spaceBefore=3 * mm,
            spaceAfter=2 * mm,
        ),
        "BodyText": base_styles["BodyText"],
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=base_styles["BodyText"],
            textColor=colors.white,
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base_styles["BodyText"],
            fontSize=8,
            leading=11,
        ),
    }

    story = []

    # Header
    story.append(
        Paragraph("BriefReady Project Analysis", styles["Title"])
    )

    add_key_value(story, "Request ID", request_id, styles)
    add_key_value(story, "Version", version_number, styles)

    if created_at:
        add_key_value(story, "Generated / Saved At", created_at, styles)

    # 1. Original request
    add_section(story, "1. Original Request", styles)
    add_list(
        story,
        [analysis_data.get("original_request", "Not provided")],
        styles,
    )

    # 2. Project brief
    add_section(story, "2. Project Brief", styles)
    brief = analysis_data.get("brief") or {}

    if isinstance(brief, dict):
        for key, value in brief.items():
            add_key_value(story, key.replace("_", " ").title(), value, styles)
    else:
        add_list(story, [brief], styles)

    # 3. Requirements
    add_section(story, "3. Requirements", styles)
    requirements = analysis_data.get("requirements") or []

    requirement_rows = []
    for item in requirements:
        if isinstance(item, dict):
            requirement_rows.append([
                item.get("category", ""),
                item.get("description", ""),
                item.get("status", ""),
                item.get("evidence") or "Not provided",
            ])

    add_table(
        story,
        ["Category", "Description", "Status", "Evidence"],
        requirement_rows,
        styles,
    )

    # 4. Completeness score
    add_section(story, "4. Completeness Score", styles)
    add_key_value(
        story,
        "Completeness Score",
        analysis_data.get("completeness_score", "Not provided"),
        styles,
    )

    # 5. Score breakdown
    add_section(story, "5. Score Breakdown", styles)
    breakdown_rows = []

    for item in analysis_data.get("score_breakdown") or []:
        if isinstance(item, dict):
            breakdown_rows.append([
                item.get("category", ""),
                item.get("score", ""),
                item.get("max_score", ""),
                item.get("reason", ""),
            ])

    add_table(
        story,
        ["Category", "Score", "Maximum", "Reason"],
        breakdown_rows,
        styles,
    )

    # 6. Vague terms
    add_section(story, "6. Vague Terms", styles)
    vague_rows = []

    for item in analysis_data.get("vague_terms") or []:
        if isinstance(item, dict):
            vague_rows.append([
                item.get("term", ""),
                item.get("explanation", ""),
            ])

    add_table(story, ["Term", "Explanation"], vague_rows, styles)

    # 7. Checklist
    add_section(story, "7. Deliverables Checklist", styles)
    checklist_rows = []

    for item in analysis_data.get("checklist") or []:
        if isinstance(item, dict):
            checklist_rows.append([
                item.get("task", ""),
                item.get("status", ""),
            ])

    add_table(story, ["Task", "Status"], checklist_rows, styles)

    # 8. Client questions
    add_section(story, "8. Client Questions", styles)
    question_rows = []

    for item in analysis_data.get("client_questions") or []:
        if isinstance(item, dict):
            question_rows.append([
                item.get("question", ""),
                item.get("priority", ""),
            ])

    add_table(
        story,
        ["Question", "Priority"],
        question_rows,
        styles,
    )

    # 9. Risks
    add_section(story, "9. Risks", styles)
    risks = analysis_data.get("risks") or []

    risk_rows = []
    for item in risks:
        if isinstance(item, dict):
            risk_rows.append([
                item.get("title", ""),
                item.get("description", ""),
                item.get("severity", ""),
                item.get("related_requirements", []),
                item.get("suggested_action", ""),
            ])

    add_table(
        story,
        [
            "Risk",
            "Description",
            "Severity",
            "Related Requirements",
            "Suggested Action",
        ],
        risk_rows,
        styles,
    )

    # 10. Scope
    add_section(story, "10. Scope Boundaries", styles)
    scope = analysis_data.get("scope") or {}

    if isinstance(scope, dict):
        for key in ["included", "excluded", "undecided"]:
            add_key_value(
                story,
                key.replace("_", " ").title(),
                ", ".join(map(safe_text, scope.get(key) or [])),
                styles,
            )

    # 11. Readiness
    add_section(story, "11. Project Readiness", styles)
    readiness = analysis_data.get("readiness") or {}

    if isinstance(readiness, dict):
        add_key_value(
            story,
            "Status",
            readiness.get("status", "Not provided"),
            styles,
        )
        add_key_value(
            story,
            "Readiness Score",
            readiness.get("readiness_score", "Not provided"),
            styles,
        )

        add_key_value(
            story,
            "Blockers",
            ", ".join(map(safe_text, readiness.get("blockers") or [])),
            styles,
        )

        add_key_value(
            story,
            "Recommendations",
            ", ".join(
                map(safe_text, readiness.get("recommendations") or [])
            ),
            styles,
        )

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"BriefReady | Page {doc.page}",
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
