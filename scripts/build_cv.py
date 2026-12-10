"""Render a one-column CV from JSON: python build_cv.py cv.json out.pdf"""
import json
import sys
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Table

MARGIN = 15 * mm
WIDTH = A4[0] - 2 * MARGIN - 12  # the page frame pads 6pt on each side
# shortcut: built-in Helvetica covers French and English, not Arabic; register a TTF if needed.
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=12.5)
NAME = ParagraphStyle("name", BODY, fontName="Helvetica-Bold", fontSize=17, leading=21, alignment=1)
CENTER = ParagraphStyle("center", BODY, alignment=1)
HEAD = ParagraphStyle("head", BODY, fontName="Helvetica-Bold", fontSize=11, spaceBefore=7)
RIGHT = ParagraphStyle("right", BODY, alignment=2)
BULLET = ParagraphStyle("bullet", BODY, leftIndent=10, bulletIndent=2)


def link(item):
    text = escape(item)
    if "@" in item:
        url = "mailto:" + item
    elif item.startswith("http"):
        url = item
    elif "/" in item and "." in item.split("/")[0] and " " not in item:
        url = "https://" + item
    else:
        return text
    return f'<a href="{escape(url, {chr(34): "&quot;"})}">{text}</a>'


def contact_rows(items):
    """Wrap between items, so no line ends with a dangling separator."""
    rows = [[]]
    for item in items:
        if rows[-1] and stringWidth("  |  ".join(rows[-1] + [item]), "Helvetica", 10) > WIDTH:
            rows.append([])
        rows[-1].append(item)
    return "<br/>".join("  |  ".join(map(link, row)) for row in rows)


def entry(e):
    title = f"<b>{escape(e['title'])}</b>"
    if e.get("subtitle"):
        title += f"<br/><i>{escape(e['subtitle'])}</i>"
    row = Table(
        [[Paragraph(title, BODY), Paragraph(escape(e.get("right", "")), RIGHT)]],
        colWidths=[WIDTH - 40 * mm, 40 * mm],
        style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
               ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 3),
               ("BOTTOMPADDING", (0, 0), (-1, -1), 0)],
    )
    return [row] + [Paragraph(escape(b), BULLET, bulletText="•") for b in e.get("bullets", [])]


def build(cv, out):
    story = [Paragraph(escape(cv["name"]), NAME)]
    if cv.get("headline"):
        story.append(Paragraph(escape(cv["headline"]), CENTER))
    story.append(Paragraph(contact_rows(cv["contact"]), CENTER))
    if cv.get("profile"):
        story.append(Paragraph(escape(cv["profile"]), ParagraphStyle("profile", BODY, spaceBefore=6)))
    for s in cv["sections"]:
        story.append(Paragraph(escape(s["title"]).upper(), HEAD))
        story.append(HRFlowable(width="100%", thickness=0.7, color="black", spaceBefore=1, spaceAfter=1))
        for e in s.get("entries", []):
            story += entry(e)
        colon = " :" if cv.get("lang", "fr") == "fr" else ":"
        for label, text in s.get("lines", []):
            story.append(Paragraph(f"<b>{escape(label)}{colon}</b> {escape(text)}", BODY))
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=12 * mm, bottomMargin=12 * mm,
                            title=f"CV - {cv['name']}", author=cv["name"])
    doc.build(story)
    return doc.page


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        pages = build(json.load(f), sys.argv[2])
    print(f"{sys.argv[2]}: {pages} page(s)" + ("" if pages == 1 else " - TOO LONG, cut content"))
