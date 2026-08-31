from datetime import date, timedelta
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


OUTPUT = Path("missed_wrestling_trips_2026-27.pdf")


def day_label(value):
    return f"{value.strftime('%a')} {value.strftime('%b')} {value.day}"


def date_range_label(start, end):
    if start == end:
        return day_label(start)
    return f"{day_label(start)}–{day_label(end)}"


def trip(event_dates, event, location, kind):
    """Include one travel day before the first event and after the last."""
    first, last = event_dates[0], event_dates[-1]
    absence_start = first - timedelta(days=1)
    absence_end = last + timedelta(days=1)
    return {
        "event_dates": date_range_label(first, last),
        "event": event,
        "location": location,
        "missed": date_range_label(absence_start, absence_end),
        "kind": kind,
    }


men_trips = [
    trip(
        [date(2026, 11, 7)],
        "Bill Musick Memorial",
        "Fresno, California",
        "Men",
    ),
    trip(
        [date(2026, 11, 20), date(2026, 11, 21)],
        "Otero College; Trinidad State College",
        "La Junta, Colorado; Trinidad, Colorado",
        "Men",
    ),
    trip(
        [date(2026, 12, 21)],
        "Wartburg Duals",
        "Las Vegas, Nevada (Flamingo Casino)",
        "Men",
    ),
    trip(
        [date(2027, 1, 22), date(2027, 1, 23)],
        "Region 18 Duals",
        "Jerome, Idaho",
        "Men",
    ),
]

women_trips = [
    trip(
        [date(2026, 12, 3)],
        "Duel vs. Gunnison, CO",
        "Gunnison, Colorado",
        "Women",
    ),
    trip(
        [date(2027, 1, 8), date(2027, 1, 9)],
        "Tracy Borah Duels; Western Colorado University Open",
        "Gunnison, Colorado",
        "Women",
    ),
    trip(
        [date(2027, 1, 15), date(2027, 1, 16)],
        "Fundraiser: Beehive Brawl",
        "Home",
        "Women",
    ),
    trip(
        [date(2027, 2, 14)],
        "Region 18 Tournament",
        "Treasure Valley CC, Idaho",
        "Women",
    ),
]


def paragraph(text, style):
    return Paragraph(text.replace("&", "&amp;"), style)


def trip_table(items, styles):
    header = [
        paragraph("<b>Event date(s)</b>", styles["tableHeader"]),
        paragraph("<b>Event(s) missed</b>", styles["tableHeader"]),
        paragraph("<b>Location</b>", styles["tableHeader"]),
        paragraph("<b>Weekdays / dates missed<br/>(includes travel)</b>", styles["tableHeader"]),
    ]
    rows = [header]
    for item in items:
        rows.append([
            paragraph(item["event_dates"], styles["tableCell"]),
            paragraph(item["event"], styles["tableCell"]),
            paragraph(item["location"], styles["tableCell"]),
            paragraph(item["missed"], styles["tableCell"]),
        ])

    table = Table(rows, colWidths=[1.25 * inch, 2.55 * inch, 2.25 * inch, 2.45 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123d61")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9cb9cf")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eaf3f9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def build_report():
    document = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=landscape(letter),
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.45 * inch,
        title="Missed Wrestling Trips — 2026–27",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#123d61"),
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="Section",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#c76917"),
        spaceBefore=10,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="Note",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=11,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#36454f"),
    ))
    styles.add(ParagraphStyle(
        name="tableHeader",
        parent=styles["BodyText"],
        fontSize=8,
        leading=9.5,
        alignment=TA_CENTER,
        textColor=colors.white,
    ))
    styles.add(ParagraphStyle(
        name="tableCell",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=10.5,
        alignment=TA_LEFT,
    ))

    story = [
        Paragraph("Missed Wrestling Trips — 2026–27", styles["ReportTitle"]),
        Paragraph(
            "Travel assumption: one day before the first event and one day after the final event. "
            "Consecutive same-team events are grouped into one trip, with only one travel day on each end.",
            styles["Note"],
        ),
        Spacer(1, 0.06 * inch),
        Paragraph("Men’s trips I will miss", styles["Section"]),
        trip_table(men_trips, styles),
        Paragraph("Women’s trips I will miss", styles["Section"]),
        trip_table(women_trips, styles),
        Spacer(1, 0.08 * inch),
        Paragraph(
            "Note: The requested Fundraiser: Beehive Brawl is listed as a home event, but is included here "
            "because it was identified as an event to miss. Event details use the Snow College 2026–27 schedules.",
            styles["Note"],
        ),
    ]
    document.build(story)


if __name__ == "__main__":
    build_report()
