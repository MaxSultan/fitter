from datetime import date, timedelta
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


OUTPUT = Path("wrestling_trips_attending_2026-27.pdf")


def label(value):
    return f"{value.strftime('%a')} {value.strftime('%b')} {value.day}"


def date_range(start, end):
    return label(start) if start == end else f"{label(start)}–{label(end)}"


def attendance(start, end, event, location):
    window_start, window_end = start - timedelta(days=1), end + timedelta(days=1)
    weekdays = sum(
        current.weekday() < 5
        for current in (window_start + timedelta(days=i)
                        for i in range((window_end - window_start).days + 1))
    )
    return {
        "event_dates": date_range(start, end),
        "event": event,
        "location": location,
        "window": date_range(window_start, window_end),
        "weekdays": str(weekdays),
    }


men = [
    attendance(date(2026, 10, 24), date(2026, 10, 24),
               "Blue & Orange Intersquad Scrimmage", "Home — Sevier Valley Center"),
    attendance(date(2026, 11, 13), date(2026, 11, 14),
               "Cornerman Luke Memorial Duals", "Home — Sevier Valley Center"),
    attendance(date(2026, 12, 4), date(2026, 12, 5),
               "Utah Tech University; Utah Tech Stampede Open", "St. George, Utah"),
    attendance(date(2026, 12, 12), date(2026, 12, 12),
               "Colorado Northwestern Community College", "Home — Sevier Valley Center"),
    attendance(date(2027, 1, 8), date(2027, 1, 9),
               "Northeastern Oklahoma A&M", "Miami, Oklahoma"),
    attendance(date(2027, 2, 4), date(2027, 2, 5),
               "Colorado Northwestern CC; Western Wyoming CC",
               "Rangely, Colorado; Rock Springs, Wyoming"),
    attendance(date(2027, 2, 14), date(2027, 2, 14),
               "Region 18 Championship", "Home — Sevier Valley Center"),
    attendance(date(2027, 3, 6), date(2027, 3, 7),
               "NJCAA National Championships", "Council Bluffs, Iowa"),
]

women = [
    attendance(date(2026, 9, 11), date(2026, 9, 11),
               "Buster's Birdie Bash Golf Tournament", "Location not listed"),
    attendance(date(2026, 9, 24), date(2026, 9, 26),
               "Team Retreat", "Beaver, Utah"),
    attendance(date(2026, 10, 9), date(2026, 10, 9),
               "Fall Festival: Mat on Main Street Alumni Duel", "Home"),
    attendance(date(2026, 10, 24), date(2026, 10, 24),
               "Blue & Orange Duel", "Home"),
    attendance(date(2026, 11, 8), date(2026, 11, 8),
               "Maveric Open", "Grand Junction, Colorado"),
    attendance(date(2026, 11, 13), date(2026, 11, 14),
               "Snow College Duels; Cornerman Luke Open", "Home"),
    attendance(date(2026, 12, 18), date(2026, 12, 18),
               "Duel vs. Gunnison, CO", "Home"),
    attendance(date(2026, 12, 20), date(2026, 12, 20),
               "Desert Duels", "Las Vegas, Nevada"),
    attendance(date(2027, 1, 23), date(2027, 1, 23),
               "4th Annual NJCAA Coaches Duels", "Home"),
    attendance(date(2027, 3, 5), date(2027, 3, 6),
               "NJCAA National Invite", "Council Bluffs, Iowa"),
]


def p(text, style):
    return Paragraph(str(text).replace("&", "&amp;"), style)


def make_table(trips, styles):
    rows = [[
        p("<b>Event date(s)</b>", styles["header"]),
        p("<b>Event(s) attending</b>", styles["header"]),
        p("<b>Location</b>", styles["header"]),
        p("<b>Travel / availability window</b>", styles["header"]),
        p("<b>Missed<br/>Mon–Fri</b>", styles["header"]),
    ]]
    for item in trips:
        rows.append([
            p(item["event_dates"], styles["cell"]),
            p(item["event"], styles["cell"]),
            p(item["location"], styles["cell"]),
            p(item["window"], styles["cell"]),
            p(item["weekdays"], styles["centerCell"]),
        ])
    table = Table(rows, colWidths=[1.25 * inch, 2.5 * inch, 2.1 * inch, 2.65 * inch, 0.75 * inch])
    table.setStyle(TableStyle([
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
    return table


def build():
    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=landscape(letter),
        leftMargin=0.45 * inch, rightMargin=0.45 * inch,
        topMargin=0.35 * inch, bottomMargin=0.35 * inch,
        title="Wrestling Trips Attending — 2026–27",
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
        name="centerCell", parent=styles["BodyText"], fontSize=9,
        leading=10, alignment=TA_CENTER,
    ))

    story = [
        Paragraph("Wrestling Trips I Will Be On — 2026–27", styles["ReportTitle"]),
        Paragraph(
            "Excludes the events identified as missed. Each window includes one travel day before "
            "the first event and one after the final event. Consecutive same-team events are grouped "
            "into one trip. “Missed Mon–Fri” counts only Monday through Friday in that window.",
            styles["Note"],
        ),
        Paragraph("Men’s events", styles["Section"]),
        make_table(men, styles),
        Paragraph("Women’s events", styles["Section"]),
        make_table(women, styles),
    ]
    document.build(story)


if __name__ == "__main__":
    build()
