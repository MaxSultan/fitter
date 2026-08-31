from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from create_attending_trips_report import men, women
from create_missed_trips_report import men_trips, women_trips


OUTPUT = Path("wrestling_trips_one_page_2026-27.pdf")


def p(text, style):
    return Paragraph(str(text).replace("&", "&amp;"), style)


def report_table(items, styles, attending, team):
    headings = ["Team", "Event date(s)", "Event(s)", "Location", "Travel window", "M–F"]
    rows = [[p(f"<b>{heading}</b>", styles["header"]) for heading in headings]]
    for item in items:
        if attending:
            window, weekdays = item["window"], item["weekdays"]
        else:
            window = item["missed"]
            weekdays = {"Men": ["1", "2", "1", "2"], "Women": ["3", "2", "2", "1"]}[team][len(rows) - 1]
        rows.append([
            p(team, styles["cell"]),
            p(item["event_dates"], styles["cell"]),
            p(item["event"], styles["cell"]),
            p(item["location"], styles["cell"]),
            p(window, styles["cell"]),
            p(weekdays, styles["number"]),
        ])
    table = Table(
        rows,
        colWidths=[0.42 * inch, 1.2 * inch, 2.55 * inch, 2.05 * inch, 2.55 * inch, 0.38 * inch],
        repeatRows=1,
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123d61")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#9cb9cf")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eaf3f9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return table


def build():
    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=landscape(letter),
        leftMargin=0.35 * inch, rightMargin=0.35 * inch,
        topMargin=0.22 * inch, bottomMargin=0.22 * inch,
        title="Wrestling Trips — 2026–27",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=15, leading=16, alignment=TA_CENTER,
        textColor=colors.HexColor("#123d61"), spaceAfter=1,
    ))
    styles.add(ParagraphStyle(
        name="Section", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=9, leading=10, textColor=colors.HexColor("#c76917"),
        spaceBefore=3, spaceAfter=1,
    ))
    styles.add(ParagraphStyle(
        name="Note", parent=styles["BodyText"], fontSize=6.5, leading=7.2,
        textColor=colors.HexColor("#36454f"), alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name="header", parent=styles["BodyText"], fontSize=5.8, leading=6.2,
        textColor=colors.white, alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name="cell", parent=styles["BodyText"], fontSize=6.2, leading=6.8,
    ))
    styles.add(ParagraphStyle(
        name="number", parent=styles["BodyText"], fontSize=7, leading=7.4,
        alignment=TA_CENTER,
    ))

    story = [
        Paragraph("Wrestling Trips — 2026–27", styles["ReportTitle"]),
        Paragraph(
            "Travel window = one day before the first event through one day after the final event. "
            "Consecutive same-team events are grouped. M–F is the number of Monday–Friday days in that window.",
            styles["Note"],
        ),
        Paragraph("Trips I Will Be On", styles["Section"]),
        report_table(men, styles, attending=True, team="Men"),
        Spacer(1, 0.02 * inch),
        report_table(women, styles, attending=True, team="Women"),
        Paragraph("Men’s Trips I Will Miss", styles["Section"]),
        report_table(men_trips, styles, attending=False, team="Men"),
        Paragraph("Women’s Trips I Will Miss", styles["Section"]),
        report_table(women_trips, styles, attending=False, team="Women"),
    ]
    document.build(story)


if __name__ == "__main__":
    build()
