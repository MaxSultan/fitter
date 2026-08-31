from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from create_attending_trips_report import men, women
from create_missed_trips_report import men_trips, women_trips


OUTPUT = Path("wrestling_trips_complete_2026-27.pdf")


def p(text, style):
    return Paragraph(str(text).replace("&", "&amp;"), style)


def table(items, styles, attending):
    if attending:
        headings = [
            "Event date(s)", "Event(s) attending", "Location",
            "Travel / availability window", "Missed<br/>Mon–Fri",
        ]
        widths = [1.25 * inch, 2.5 * inch, 2.1 * inch, 2.65 * inch, 0.75 * inch]
        records = [
            [item["event_dates"], item["event"], item["location"], item["window"], item["weekdays"]]
            for item in items
        ]
    else:
        headings = [
            "Event date(s)", "Event(s) missed", "Location",
            "Weekdays / dates missed<br/>(includes travel)",
        ]
        widths = [1.25 * inch, 2.8 * inch, 2.35 * inch, 2.85 * inch]
        records = [
            [item["event_dates"], item["event"], item["location"], item["missed"]]
            for item in items
        ]

    rows = [[p(f"<b>{heading}</b>", styles["header"]) for heading in headings]]
    for record in records:
        rows.append([
            p(value, styles["centerCell"] if attending and index == 4 else styles["cell"])
            for index, value in enumerate(record)
        ])
    result = Table(rows, colWidths=widths, repeatRows=1)
    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123d61")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9cb9cf")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eaf3f9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return result


def build():
    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=landscape(letter),
        leftMargin=0.45 * inch, rightMargin=0.45 * inch,
        topMargin=0.35 * inch, bottomMargin=0.35 * inch,
        title="Wrestling Trips — 2026–27",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=19, leading=22, alignment=TA_CENTER,
        textColor=colors.HexColor("#123d61"), spaceAfter=3,
    ))
    styles.add(ParagraphStyle(
        name="Section", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=12, leading=14, textColor=colors.HexColor("#c76917"),
        spaceBefore=7, spaceAfter=3,
    ))
    styles.add(ParagraphStyle(
        name="Note", parent=styles["BodyText"], fontSize=8, leading=9.5,
        alignment=TA_LEFT, textColor=colors.HexColor("#36454f"),
    ))
    styles.add(ParagraphStyle(
        name="header", parent=styles["BodyText"], fontSize=7.5, leading=8.5,
        alignment=TA_CENTER, textColor=colors.white,
    ))
    styles.add(ParagraphStyle(
        name="cell", parent=styles["BodyText"], fontSize=7.5, leading=8.8,
        alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        name="centerCell", parent=styles["BodyText"], fontSize=9, leading=10,
        alignment=TA_CENTER,
    ))

    story = [
        Paragraph("Wrestling Trips — 2026–27", styles["ReportTitle"]),
        Paragraph(
            "Each travel window includes one day before the first event and one day after the final event. "
            "Consecutive same-team events are grouped into one trip. “Missed Mon–Fri” counts only Monday through Friday.",
            styles["Note"],
        ),
        Paragraph("Trips I will be on — Men’s events", styles["Section"]),
        table(men, styles, attending=True),
        Paragraph("Trips I will be on — Women’s events", styles["Section"]),
        table(women, styles, attending=True),
        PageBreak(),
        Paragraph("Trips I Will Miss — Men’s Events", styles["ReportTitle"]),
        Paragraph(
            "Each missed-trip window includes one travel day before the first event and one after the final event.",
            styles["Note"],
        ),
        Spacer(1, 0.04 * inch),
        table(men_trips, styles, attending=False),
        Paragraph("Trips I Will Miss — Women’s Events", styles["Section"]),
        table(women_trips, styles, attending=False),
        Spacer(1, 0.08 * inch),
        Paragraph(
            "The Fundraiser: Beehive Brawl is listed as a home event, but remains included because it was identified as an event to miss.",
            styles["Note"],
        ),
    ]
    document.build(story)


if __name__ == "__main__":
    build()
