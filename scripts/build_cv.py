"""Render a one-page, one-column CV from JSON: python build_cv.py cv.json out.pdf

Font size is fixed. Spacing stretches or tightens so the content sits well on one A4 page.
"""
import io
import json
import sys
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table

ACCENT = HexColor("#1F4E79")
GRAY = HexColor("#555555")
MARGIN = 14 * mm
WIDTH = A4[0] - 2 * MARGIN - 12  # the page frame pads 6pt on each side
# shortcut: built-in Times covers French and English, not Arabic; register a TTF if needed.
ENTRY_KEYS = {"title", "tech", "url", "location", "subtitle", "dates", "bullets"}


def styles(scale):
    body = ParagraphStyle("body", fontName="Times-Roman", fontSize=10.5,
                          leading=min(14, max(11.6, 12.6 * scale)))
    return {
        "body": body,
        "name": ParagraphStyle("name", body, fontName="Times-Bold", fontSize=22, leading=26, alignment=1),
        "headline": ParagraphStyle("headline", body, fontSize=11, textColor=GRAY, alignment=1),
        "contact": ParagraphStyle("contact", body, fontSize=10, alignment=1, spaceBefore=2),
        "head": ParagraphStyle("head", body, fontName="Times-Bold", fontSize=12.5, leading=15,
                               textColor=ACCENT, spaceBefore=7 * scale),
        "right": ParagraphStyle("right", body, fontName="Times-Italic", fontSize=10, alignment=2),
        "bullet": ParagraphStyle("bullet", body, leftIndent=11, bulletIndent=2),
    }


def href(url, text=None):
    full = url if url.startswith(("http", "mailto:")) else "https://" + url
    return (f'<a href="{escape(full, {chr(34): "&quot;"})}" color="#1F4E79">'
            f"{escape(text or url)}</a>")


def contact_item(item):
    if " " in item or "." not in item:  # city, phone
        return escape(item)
    if "@" in item and "/" not in item:
        return href("mailto:" + item, item)
    return href(item)


def contact_rows(items):
    """One line if it fits, else two balanced lines, never splitting an item."""
    gap = "\u00a0" * 3 + "|" + "\u00a0" * 3
    half = (len(items) + 1) // 2
    fits = stringWidth(gap.join(items), "Times-Roman", 10) <= WIDTH
    rows = [items] if fits else [items[:half], items[half:]]
    return "<br/>".join(gap.join(map(contact_item, row)) for row in rows)


def two_columns(left, right, st):
    right_width = stringWidth(right, "Times-Italic", 10) + 8
    return Table(
        [[Paragraph(left, st["body"]), Paragraph(escape(right), st["right"])]],
        colWidths=[WIDTH - right_width, right_width],
        style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
               ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
               ("BOTTOMPADDING", (0, 0), (-1, -1), 0)],
    )


def entry(e, st):
    unknown = set(e) - ENTRY_KEYS
    if unknown:
        sys.exit(f"Unknown entry field(s) {sorted(unknown)}. Allowed: {sorted(ENTRY_KEYS)}")
    title = f"<b>{escape(e['title'])}</b>"
    if e.get("url"):
        title += f"  |  {href(e['url'])}"
    flow = [two_columns(title, e.get("location", ""), st)]
    if e.get("tech"):
        flow.append(Paragraph(f"<i>{escape(e['tech'])}</i>", st["body"]))
    if e.get("subtitle") or e.get("dates"):
        flow.append(two_columns(f"<i>{escape(e.get('subtitle', ''))}</i>", e.get("dates", ""), st))
    return flow + [Paragraph(escape(b), st["bullet"], bulletText="•") for b in e.get("bullets", [])]


def story(cv, scale):
    st = styles(scale)
    flow = [Paragraph(escape(cv["name"]), st["name"])]
    if cv.get("headline"):
        flow.append(Paragraph(escape(cv["headline"]), st["headline"]))
    flow.append(Paragraph(contact_rows(cv["contact"]), st["contact"]))
    french = cv.get("lang", "fr") == "fr"

    def heading(title):
        flow.append(Paragraph(escape(title), st["head"]))
        flow.append(HRFlowable(width="100%", thickness=0.8, color=ACCENT, spaceBefore=1, spaceAfter=3 * scale))

    if cv.get("profile"):
        heading("Profil" if french else "Profile")
        flow.append(Paragraph(escape(cv["profile"]), st["body"]))
    colon = "\u00a0:" if french else ":"
    for s in cv["sections"]:
        heading(s["title"])
        for i, e in enumerate(s.get("entries", [])):
            if i:
                flow.append(Spacer(1, 3.5 * scale))
            flow += entry(e, st)
        for label, text in s.get("lines", []):
            prefix = f"<b>{escape(label)}{colon}</b> " if label else ""
            flow.append(Paragraph(prefix + escape(text), st["body"]))
    return flow


class Doc(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        self.fill = (A4[1] - self.topMargin - self.frame._y) / (A4[1] - self.topMargin - self.bottomMargin)


def render(cv, scale):
    buffer = io.BytesIO()
    doc = Doc(buffer, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=10 * mm,
              bottomMargin=10 * mm, title=f"CV - {cv['name']}", author=cv["name"])
    doc.build(story(cv, scale))
    return doc, buffer.getvalue()


def check_characters(cv):
    bad = set()
    for ch in json.dumps(cv, ensure_ascii=False):
        try:
            ch.encode("cp1252")
        except UnicodeEncodeError:
            bad.add(f"U+{ord(ch):04X}")
    if bad:
        sys.exit("The font cannot draw these characters, replace them: " + ", ".join(sorted(bad)))


def build(cv, out):
    check_characters(cv)
    for step in range(200, 75, -5):  # roomiest spacing that still fits one page
        doc, data = render(cv, step / 100)
        if doc.page == 1:
            doc.scale = step / 100
            break
    else:
        sys.exit(f"{doc.page} pages even with tight spacing - cut content (nothing written)")
    with open(out, "wb") as f:
        f.write(data)
    return doc


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        result = build(json.load(f), sys.argv[2])
    print(f"{sys.argv[2]}: 1 page, {result.fill:.0%} filled, spacing x{result.scale:.2f}")
    if result.fill < 0.9:
        print("LAYOUT: TOO EMPTY - add relevant content the student confirmed")
    elif result.scale < 0.95:
        print("LAYOUT: CRAMPED - cut or shorten the least relevant content")
    else:
        print("LAYOUT: OK")
