"""Shared PDF styles, page template, table helper and diagram kit for the SRS."""
import sys, math
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Image, KeepTogether, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing, Rect, Circle, Ellipse, Line, Polygon, String, PolyLine, Group
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping


F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Cal", F + "calibri.ttf"))
pdfmetrics.registerFont(TTFont("Cal-B", F + "calibrib.ttf"))
pdfmetrics.registerFont(TTFont("Cal-I", F + "calibrii.ttf"))
pdfmetrics.registerFont(TTFont("Cal-BI", F + "calibriz.ttf"))
addMapping("Cal", 0, 0, "Cal"); addMapping("Cal", 1, 0, "Cal-B")
addMapping("Cal", 0, 1, "Cal-I"); addMapping("Cal", 1, 1, "Cal-BI")

FOOTER = "Software Requirements Specification | Phase 2"
TOC_SUB = ()

NAVY = colors.HexColor("#1F3864")
BLUE = colors.HexColor("#2E5C8A")
HEAD = colors.HexColor("#DCE6F2")
GRID = colors.HexColor("#8EA9C8")
ZEBRA = colors.HexColor("#F5F8FC")
ACT = colors.HexColor("#EAF1FB")
DEC = colors.HexColor("#FFF4D6")
DECB = colors.HexColor("#C9A227")

body = ParagraphStyle("body", fontName="Cal", fontSize=10.5, leading=14, spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=9.5, leading=12, spaceAfter=0)
smallb = ParagraphStyle("smallb", parent=small, fontName="Cal-B")
note = ParagraphStyle("note", parent=body, fontName="Cal-I", fontSize=9.5, leading=12.5,
                      textColor=colors.HexColor("#404040"))
bullet = ParagraphStyle("bullet", parent=body, leftIndent=16, bulletIndent=4, spaceAfter=2)
h1 = ParagraphStyle("h1", fontName="Cal-B", fontSize=17, leading=21, textColor=NAVY,
                    spaceBefore=4, spaceAfter=8, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName="Cal-B", fontSize=12.5, leading=16, textColor=BLUE,
                    spaceBefore=8, spaceAfter=4, keepWithNext=1)
cap = ParagraphStyle("cap", parent=note, alignment=TA_CENTER, spaceBefore=4)


class Doc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, pagesize=letter, leftMargin=54, rightMargin=54,
                         topMargin=60, bottomMargin=54, **kw)
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("p", [fr], onPage=self.deco)])

    def deco(self, c, doc):
        c.saveState()
        c.setFont("Cal", 8.5); c.setFillColor(colors.HexColor("#555555"))
        c.drawCentredString(letter[0] / 2, letter[1] - 34,
                            "UNIVERSITY STUDENT QUEUE MANAGEMENT SYSTEM (USQMS)")
        c.setStrokeColor(GRID); c.setLineWidth(0.6)
        c.line(54, letter[1] - 40, letter[0] - 54, letter[1] - 40)
        c.line(54, 40, letter[0] - 54, 40)
        c.drawString(54, 28, FOOTER)
        if doc.page > 1:
            c.drawRightString(letter[0] - 54, 28, "Page %d" % doc.page)
        c.restoreState()

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            lvl = 0 if f.style.name == "h1" else 1
            if lvl == 0 or f.getPlainText().split(" ")[0].rsplit(".", 1)[0] + "." in TOC_SUB:
                self.notify("TOCEntry", (lvl, f.getPlainText(), self.page))


def P(t, s=body): return Paragraph(t, s)
def B(items): return [Paragraph(i, bullet, bulletText="\u2022") for i in items]
W = letter[0] - 108  # 504


def table(rows, widths, head=True, zebra=True, extra=None):
    data = [[c if not isinstance(c, str) else Paragraph(c, smallb if (head and r == 0) else small)
             for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.5, GRID),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if head:
        st.append(("BACKGROUND", (0, 0), (-1, 0), HEAD))
    if zebra:
        for r in range(2 if head else 1, len(rows), 2):
            st.append(("BACKGROUND", (0, r), (-1, r), ZEBRA))
    if extra: st += extra
    t.setStyle(TableStyle(st))
    return t


# ---------------------------------------------------------------- diagram kit
class Dia:
    """Top-down coordinate helper around a reportlab Drawing."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.d = Drawing(w, h)

    def Y(self, y): return self.h - y

    def text(self, x, y, s, size=8.5, font="Cal", anchor="middle", color=colors.black):
        self.d.add(String(x, self.Y(y), s, fontName=font, fontSize=size, textAnchor=anchor,
                          fillColor=color))

    def wrap(self, s, width, size):
        words, lines, cur = s.split(), [], ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if pdfmetrics.stringWidth(t, "Cal", size) <= width: cur = t
            else: lines.append(cur); cur = w_
        lines.append(cur)
        return lines

    def lanes(self, names, xs, top=0, head=20):
        self.d.add(Rect(xs[0], 0, xs[-1] - xs[0], self.h - top, fillColor=None,
                        strokeColor=colors.HexColor("#7F7F7F"), strokeWidth=0.9))
        for i, n in enumerate(names):
            x0, x1 = xs[i], xs[i + 1]
            self.d.add(Rect(x0, self.Y(top + head), x1 - x0, head, fillColor=HEAD,
                            strokeColor=colors.HexColor("#7F7F7F"), strokeWidth=0.9))
            self.text((x0 + x1) / 2, top + head - 6, n, 10, "Cal-B", color=NAVY)
            if i:
                self.d.add(Line(x0, 0, x0, self.Y(top), strokeColor=colors.HexColor("#7F7F7F"),
                                strokeWidth=0.9))

    def action(self, x, y, w, s, size=8.5):
        lines = self.wrap(s, w - 10, size)
        h = max(26, len(lines) * (size + 2) + 10)
        self.d.add(Rect(x - w / 2, self.Y(y + h / 2), w, h, rx=7, ry=7, fillColor=ACT,
                        strokeColor=BLUE, strokeWidth=0.9))
        y0 = y - (len(lines) - 1) * (size + 2) / 2 + size * 0.35
        for i, l in enumerate(lines):
            self.text(x, y0 + i * (size + 2), l, size)
        return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)

    def diamond(self, x, y, label=None, r=13, side="above"):
        self.d.add(Polygon([x, self.Y(y - r), x + r, self.Y(y), x, self.Y(y + r), x - r, self.Y(y)],
                           fillColor=DEC, strokeColor=DECB, strokeWidth=0.9))
        if label:
            if side == "aboveleft":
                self.text(x - 8, y - 9, label, 8, "Cal-I", "end", colors.HexColor("#6B5300"))
            elif side == "left":
                self.text(x - r - 4, y + 3, label, 8, "Cal-I", "end", colors.HexColor("#6B5300"))
            elif side == "right":
                self.text(x + r + 4, y + 3, label, 8, "Cal-I", "start", colors.HexColor("#6B5300"))

    def start(self, x, y):
        self.d.add(Circle(x, self.Y(y), 7, fillColor=colors.black, strokeColor=None))

    def final(self, x, y):
        self.d.add(Circle(x, self.Y(y), 8, fillColor=colors.white, strokeColor=colors.black,
                          strokeWidth=1))
        self.d.add(Circle(x, self.Y(y), 5, fillColor=colors.black, strokeColor=None))

    def arrow(self, pts, label=None, lpos=None, anchor="start"):
        flat = []
        for (x, y) in pts: flat += [x, self.Y(y)]
        self.d.add(PolyLine(flat, strokeColor=colors.black, strokeWidth=0.9))
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        a = math.atan2(self.Y(y2) - self.Y(y1), x2 - x1)
        L, s = 6.5, 0.42
        X2, Y2 = x2, self.Y(y2)
        self.d.add(Polygon([X2, Y2, X2 - L * math.cos(a - s), Y2 - L * math.sin(a - s),
                            X2 - L * math.cos(a + s), Y2 - L * math.sin(a + s)],
                           fillColor=colors.black, strokeColor=None))
        if label:
            self.text(lpos[0], lpos[1], label, 8, "Cal", anchor, colors.HexColor("#333333"))


# ---- 7.1 Student joins a queue
def act_join2():
    """Cleaner version: both rejection flows merge into one final node."""
    D = Dia(W, 560)
    SX, MX, EX = 95, 290, 432
    D.lanes(["Student", "System"], [0, 190, W])
    D.start(SX, 40)
    D.arrow([(SX, 47), (SX, 62)])
    D.action(SX, 76, 150, "Open the Available Services page")
    D.arrow([(SX + 75, 76), (MX - 80, 76)])
    D.action(MX, 76, 160, "Retrieve open services with their waiting counts")
    D.arrow([(MX, 92), (MX, 112)])
    D.action(MX, 126, 160, "Display the list of open services")
    D.arrow([(MX - 80, 126), (SX + 75, 126)])
    D.action(SX, 126, 150, "Select a service and click Join Queue")
    D.arrow([(SX, 139), (SX, 182), (MX - 80, 182)])
    D.action(MX, 182, 160, "Check the selected service's status")
    D.arrow([(MX, 195), (MX, 222)])
    D.diamond(MX, 235, "service open?", side="left")
    D.arrow([(MX + 13, 235), (EX - 55, 235)], "[closed]", (MX + 17, 230))
    D.action(EX, 235, 110, "Show \"service is closed\"")
    D.arrow([(MX, 248), (MX, 272)], "[open]", (MX + 5, 263))
    D.action(MX, 288, 160, "Check whether the student already holds an active ticket")
    D.arrow([(MX, 305), (MX, 328)])
    D.diamond(MX, 341, "active ticket?", side="left")
    D.arrow([(MX + 13, 341), (EX - 55, 341)], "[yes]", (MX + 17, 336))
    D.action(EX, 341, 110, "Show \"you already have an active ticket\"")
    # error merge
    D.arrow([(EX, 248), (EX, 262), (W - 14, 262), (W - 14, 377), (EX + 13, 390)])
    D.arrow([(EX, 358), (EX, 377)])
    D.diamond(EX, 390)
    D.arrow([(EX, 403), (EX, 418)])
    D.final(EX, 427)
    D.arrow([(MX, 354), (MX, 376)], "[no]", (MX + 5, 368))
    D.action(MX, 392, 160, "Allocate the next number (today's highest + 1, retry if taken)")
    D.arrow([(MX, 409), (MX, 426)])
    D.action(MX, 439, 160, "Save the ticket (status = Waiting)")
    D.arrow([(MX, 452), (MX, 472)])
    D.action(MX, 488, 160, "Display ticket number, service, date and queue position")
    D.arrow([(MX - 80, 488), (SX + 75, 488)])
    D.action(SX, 488, 150, "View the ticket and wait to be called")
    D.arrow([(SX, 501), (SX, 528)])
    D.final(SX, 537)
    return D.d


# ---- 7.2 Staff calls next ticket and handles it
def act_staff2():
    D = Dia(W, 610)
    SX, MX, EX = 95, 285, 420
    FX = W - 13
    D.lanes(["Staff", "System"], [0, 190, W])
    grey = colors.HexColor("#333333")
    D.start(SX, 40)
    D.arrow([(SX, 47), (SX, 62)])
    D.action(SX, 76, 150, "Open the queue of a service")
    D.arrow([(SX + 75, 76), (MX - 80, 76)])
    D.action(MX, 76, 160, "Verify the staff-service assignment")
    D.arrow([(MX, 89), (MX, 112)])
    D.diamond(MX, 125, "assigned?", side="left")
    D.arrow([(MX + 13, 125), (EX - 50, 125)], "[no]", (MX + 17, 120))
    D.action(EX, 125, 100, "Reject the request (access denied)")
    D.arrow([(EX + 50, 125), (FX - 9, 125)]); D.final(FX, 125)
    D.arrow([(MX, 138), (MX, 160)], "[yes]", (MX + 5, 152))
    D.action(MX, 175, 160, "Display the Serving ticket and the Waiting list")
    D.arrow([(MX - 80, 175), (SX + 75, 175)])
    D.action(SX, 175, 150, "Click Call Next")
    D.arrow([(SX, 188), (SX, 225), (MX - 13, 225)])
    D.diamond(MX, 225, "ticket already Serving?", side="aboveleft")
    D.arrow([(MX + 13, 225), (EX - 50, 225)], "[yes]", (MX + 17, 220))
    D.action(EX, 225, 100, "Show \"complete or skip the current ticket first\"")
    D.arrow([(EX + 50, 225), (FX - 9, 225)]); D.final(FX, 225)
    D.arrow([(MX, 238), (MX, 262)], "[no]", (MX + 5, 254))
    D.diamond(MX, 275, "Waiting ticket exists?", side="left")
    D.arrow([(MX + 13, 275), (EX - 50, 275)], "[no]", (MX + 17, 270))
    D.action(EX, 275, 100, "Show \"the queue is empty\"")
    D.arrow([(EX + 50, 275), (FX - 9, 275)]); D.final(FX, 275)
    D.arrow([(MX, 288), (MX, 310)], "[yes]", (MX + 5, 302))
    D.action(MX, 325, 160, "Select the oldest Waiting ticket (earliest created_at)")
    D.arrow([(MX, 342), (MX, 360)])
    D.action(MX, 375, 160, "Set the ticket's status to Serving in one transaction")
    D.arrow([(MX, 392), (MX, 410)])
    D.action(MX, 425, 160, "Show the called ticket on staff and student screens")
    D.arrow([(MX - 80, 425), (SX + 75, 425)])
    D.action(SX, 425, 150, "Serve the student at the counter")
    D.arrow([(SX, 438), (SX, 459)])
    D.diamond(SX, 472, "student present?", side="aboveleft")
    D.arrow([(SX - 13, 472), (48, 472), (48, 500)], "[yes]", (20, 490))
    D.arrow([(SX + 13, 472), (145, 472), (145, 500)], "[no]", (149, 490))
    D.action(48, 513, 84, "Click Complete")
    D.action(145, 513, 84, "Click Skip")
    D.arrow([(145 + 42, 513), (MX - 70, 513)])
    D.action(MX, 513, 140, "Set status = Skipped")
    D.arrow([(48, 526), (48, 560), (MX - 70, 560)])
    D.action(MX, 560, 140, "Set status = Completed")
    D.arrow([(MX + 70, 513), (EX, 513), (EX, 523)])
    D.arrow([(MX + 70, 560), (EX, 560), (EX, 549)])
    D.diamond(EX, 536)
    D.arrow([(EX + 13, 536), (FX - 9, 536)]); D.final(FX, 536)
    return D.d


# ---- 7.3 Student monitors / cancels ticket
def act_cancel():
    D = Dia(W, 560)
    SX, MX, EX = 95, 285, 430
    D.lanes(["Student", "System"], [0, 190, W])
    D.start(SX, 40)
    D.arrow([(SX, 47), (SX, 62)])
    D.action(SX, 76, 150, "Open the My Ticket page")
    D.arrow([(SX + 75, 76), (MX - 80, 76)])
    D.action(MX, 76, 160, "Load the student's active ticket")
    D.arrow([(MX, 89), (MX, 112)])
    D.diamond(MX, 125, "active ticket found?", side="left")
    D.arrow([(MX + 13, 125), (EX - 55, 125)], "[no]", (MX + 17, 120))
    D.action(EX, 125, 110, "Show \"you have no active ticket\"")
    D.arrow([(EX + 55, 125), (W - 16, 125), (W - 16, 146)])
    D.final(W - 16, 155)
    D.arrow([(MX, 138), (MX, 160)], "[yes]", (MX + 5, 152))
    D.diamond(MX, 173)  # merge for refresh loop
    D.arrow([(MX, 186), (MX, 202)])
    D.action(MX, 219, 160, "Display status, the Serving number and Waiting tickets ahead")
    D.arrow([(MX, 236), (MX, 256)])
    D.diamond(MX, 269, "ticket status?", side="left")
    D.arrow([(MX + 13, 269), (EX - 55, 269)], "[Serving]", (MX + 17, 264))
    D.action(EX, 269, 110, "Show \"It is your turn - go to the counter\"")
    D.arrow([(EX, 286), (EX, 306)])
    D.final(EX, 315)
    D.arrow([(MX, 282), (MX, 300), (SX + 13, 300)], "[Waiting]", (MX - 50, 295))
    D.diamond(SX, 300, "cancel ticket?", side="left")
    D.arrow([(SX, 287), (SX, 173), (MX - 13, 173)], "[no] / refresh after 5 s", (SX + 5, 166))
    D.arrow([(SX, 313), (SX, 340)], "[yes]", (SX + 5, 330))
    D.action(SX, 355, 150, "Click Cancel and confirm")
    D.arrow([(SX + 75, 355), (MX - 13, 355)])
    D.diamond(MX, 355, "still Waiting?", side="aboveleft")
    D.arrow([(MX + 13, 355), (EX - 55, 355)], "[no]", (MX + 17, 350))
    D.action(EX, 355, 110, "Reject: a called ticket cannot be cancelled")
    D.arrow([(MX, 368), (MX, 410)], "[yes]", (MX + 5, 396))
    D.action(MX, 425, 160, "Set status = Cancelled")
    D.arrow([(MX, 438), (MX, 455)])
    D.action(MX, 470, 160, "Remove it from the queue and recalculate positions")
    D.arrow([(MX - 80, 470), (SX + 75, 470)])
    D.action(SX, 470, 150, "See the cancellation confirmation")
    D.arrow([(SX, 483), (SX, 518)])
    D.final(SX, 527)
    D.arrow([(EX, 372), (EX, 395)])
    D.final(EX, 404)
    return D.d


# ---- Use-case diagram
def usecase():
    D = Dia(W, 390)
    bx0, bx1, by0, by1 = 100, 404, 15, 375
    D.d.add(Rect(bx0, D.Y(by1), bx1 - bx0, by1 - by0, fillColor=colors.HexColor("#FBFCFE"),
                 strokeColor=colors.HexColor("#555555"), strokeWidth=1))
    D.text((bx0 + bx1) / 2, by0 + 14, "University Student Queue Management System", 9.5, "Cal-B")

    def actor(x, y, name):
        g = colors.black
        D.d.add(Circle(x, D.Y(y - 22), 6, fillColor=colors.white, strokeColor=g, strokeWidth=1))
        D.d.add(Line(x, D.Y(y - 16), x, D.Y(y + 4), strokeColor=g, strokeWidth=1))
        D.d.add(Line(x - 11, D.Y(y - 9), x + 11, D.Y(y - 9), strokeColor=g, strokeWidth=1))
        D.d.add(Line(x, D.Y(y + 4), x - 9, D.Y(y + 18), strokeColor=g, strokeWidth=1))
        D.d.add(Line(x, D.Y(y + 4), x + 9, D.Y(y + 18), strokeColor=g, strokeWidth=1))
        D.text(x, y + 30, name, 9, "Cal-B")
        return (x, y - 6)

    UC = {}
    def uc(key, x, y, label, w=118, h=32):
        D.d.add(Ellipse(x, D.Y(y), w / 2, h / 2, fillColor=ACT, strokeColor=BLUE, strokeWidth=0.9))
        lines = D.wrap(label, w - 22, 8.5)
        y0 = y - (len(lines) - 1) * 5 + 3
        for i, l in enumerate(lines): D.text(x, y0 + i * 10, l, 8.5)
        UC[key] = (x, y, w / 2, h / 2)

    def link(a, key):
        x, y, rx, ry = UC[key]
        ax, ay = a
        ang = math.atan2((ay - y) / ry, (ax - x) / rx)
        ex, ey = x + rx * math.cos(ang), y + ry * math.sin(ang)
        D.d.add(Line(ax, D.Y(ay), ex, D.Y(ey), strokeColor=colors.HexColor("#333333"),
                     strokeWidth=0.8))

    sx, tx = 190, 320
    uc("svc", sx, 55, "View available services")
    uc("join", sx, 100, "Join queue / get ticket")
    uc("view", sx, 145, "View ticket status")
    uc("cancel", sx, 190, "Cancel waiting ticket")
    uc("q", tx, 55, "View assigned queue")
    uc("next", tx, 100, "Call next ticket")
    uc("comp", tx, 145, "Complete ticket")
    uc("skip", tx, 190, "Skip ticket")
    uc("login", sx, 250, "Log in")
    uc("msvc", tx, 310, "Manage services")
    uc("mstaff", tx, 352, "Manage staff & assignments")

    st = actor(45, 135, "Student")
    sf = actor(460, 190, "Staff")
    ad = actor(460, 340, "Admin")
    for k in ("svc", "join", "view", "cancel", "login"): link((st[0] + 8, st[1]), k)
    for k in ("q", "next", "comp", "skip", "login"): link((sf[0] - 8, sf[1]), k)
    for k in ("msvc", "mstaff", "login"): link((ad[0] - 8, ad[1]), k)
    return D.d


def fit(d, maxh):
    if d.height <= maxh: return d
    k = maxh / d.height
    g = Group(*d.contents); g.transform = (k, 0, 0, k, (d.width - d.width * k) / 2, 0)
    nd = Drawing(d.width, maxh); nd.add(g); return nd


