"""Build the project poster:  cd docs/srs ; ..\\..\\.venv\\Scripts\\python build_poster.py [60x100|A3]

Default is the 60 x 100 cm print size the course asks for; "A3" gives a small proof copy.

Optional files (used automatically when present):
    docs/poster_assets/logo_left.png    faculty / department logo
    docs/poster_assets/logo_right.png   university logo
VIDEOS holds the demo video links; each gets its own QR code.
"""
import os
import sys

from PIL import Image as PILImage
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from kit import colors

GITHUB_URL = "https://github.com/ya2seen/Software-Engineer"
VIDEOS = [("PART 1", "https://youtu.be/vRAP3JBJtVM"),
          ("PART 2", "https://youtu.be/3GIU0xO7W6Q")]

TEAM = [("Sameh Hassan Rafet", "692400159"), ("Yassin Amr Kotb", "692400629"),
        ("Yousef Mohamed Sayed", "692400265"), ("Youssef Mohsen Khairy", "622500010"),
        ("Khaled Tokal Ali", "622500011"), ("Yassin Zakaria Farouk", "692400164")]

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
SHOTS = os.path.join(DOCS, "screenshots")
ASSETS = os.path.join(DOCS, "poster_assets")
FORMAT = sys.argv[1] if len(sys.argv) > 1 else "60x100"
# The layout is drawn on a design canvas as wide as A3; the 60 x 100 cm poster has a taller
# canvas (same 0.6 ratio) and the extra height X is shared out between the rows.
PW = A3[0]
if FORMAT == "A3":
    PH, PAGE = A3[1], A3
else:
    PH, PAGE = PW * 100 / 60, (600 * mm, 1000 * mm)
X = PH - A3[1]
OUT = os.path.join(DOCS, "USQMS_Poster_%s.pdf" % FORMAT)
M = 28
IW = PW - 2 * M
NAVY = colors.HexColor("#123C6E")
BLUE = colors.HexColor("#1E63B5")
TEAL = colors.HexColor("#1BA6B8")
EDGE = colors.HexColor("#7EA6D8")
BOXF = colors.HexColor("#F7FAFE")
INK = colors.HexColor("#1D2733")

body = ParagraphStyle("b", fontName="Cal", fontSize=10.6 + X * 0.004, leading=13.6 + X * 0.005, textColor=INK, alignment=TA_JUSTIFY)
item = ParagraphStyle("i", fontName="Cal-B", fontSize=10.6, leading=13.2, textColor=INK)
small = ParagraphStyle("s", fontName="Cal", fontSize=9.6, leading=12, textColor=INK)
cap = ParagraphStyle("c", fontName="Cal-I", fontSize=9, leading=11, textColor=colors.HexColor("#3C4B5C"), alignment=1)

c = canvas.Canvas(OUT, pagesize=PAGE)
c.scale(PAGE[0] / PW, PAGE[1] / PH)
c.setTitle("USQMS – Project Poster")


# ------------------------------------------------------------------ helpers
def para(text, x, y_top, w, style=body):
    p = Paragraph(text, style)
    _, h = p.wrap(w, 2000)
    p.drawOn(c, x, y_top - h)
    return y_top - h


def section(x, y_top, w, h, num, title, boxed=True):
    """Rounded box with a numbered pill title sitting on its top edge. Returns the y where content starts."""
    if boxed:
        c.setFillColor(BOXF); c.setStrokeColor(EDGE); c.setLineWidth(1.3)
        c.roundRect(x, y_top - h, w, h, 14, fill=1, stroke=1)
    t = title.upper()
    tw = stringWidth(t, "Cal-B", 12)
    pw = tw + 40
    px = x + (w - pw) / 2
    c.setFillColor(BLUE); c.setStrokeColor(colors.white); c.setLineWidth(1.2)
    c.roundRect(px, y_top - 11, pw, 22, 4, fill=1, stroke=1)
    c.setFillColor(NAVY); c.circle(px + 2, y_top, 13, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Cal-B", 13); c.drawCentredString(px + 2, y_top - 4.5, str(num))
    c.setFont("Cal-B", 12); c.drawString(px + 22, y_top - 4.2, t)
    return y_top - 24


def tick(x, y, size, color, width=1.8):
    """Draw a check mark whose box starts at (x, y) bottom-left."""
    c.saveState(); c.setStrokeColor(color); c.setLineWidth(width); c.setLineCap(1); c.setLineJoin(1)
    p = c.beginPath(); p.moveTo(x, y + size * 0.5); p.lineTo(x + size * 0.38, y + size * 0.12)
    p.lineTo(x + size, y + size * 0.9); c.drawPath(p, stroke=1, fill=0); c.restoreState()


def marks(items, x, y, w, kind, gap=6, style=item):
    """List with a drawn marker: box (problem), check (solution), ring (features)."""
    for it in items:
        p = Paragraph(it, style)
        _, h = p.wrap(w - 22, 500)
        cy = y - 7
        c.setStrokeColor(NAVY); c.setLineWidth(1.1); c.setFillColor(colors.white)
        if kind == "box":
            c.rect(x + 1, cy - 4.5, 9, 9, fill=1, stroke=1)
        elif kind == "ring":
            c.circle(x + 5.5, cy, 3.6, fill=1, stroke=1)
        else:
            tick(x, cy - 4.5, 10, TEAL)
        p.drawOn(c, x + 20, y - h)
        y -= h + gap
    return y


def image(path, x, y_top, w, h=None, radius=6, border=EDGE):
    iw, ih = PILImage.open(path).size
    if h is None:
        h = w * ih / iw
    c.saveState()
    pth = c.beginPath(); pth.roundRect(x, y_top - h, w, h, radius)
    c.clipPath(pth, stroke=0, fill=0)
    c.drawImage(path, x, y_top - h, w, h)
    c.restoreState()
    c.setStrokeColor(border); c.setLineWidth(1); c.roundRect(x, y_top - h, w, h, radius)
    return y_top - h


def phone(name, x, y_top, h):
    """Mobile screenshot inside a simple phone frame."""
    path = os.path.join(SHOTS, name + ".png")
    iw, ih = PILImage.open(path).size
    sw = (h - 16) * iw / ih
    fw = sw + 10
    c.setFillColor(colors.HexColor("#14202E")); c.roundRect(x, y_top - h, fw, h, 12, fill=1, stroke=0)
    image(path, x + 5, y_top - 8, sw, h - 16, radius=4, border=colors.HexColor("#14202E"))
    c.setFillColor(colors.HexColor("#3A4757")); c.roundRect(x + fw / 2 - 10, y_top - 5.5, 20, 2.5, 1.2, fill=1, stroke=0)
    return fw


def browser(name, x, y_top, w):
    """Desktop screenshot inside a browser-window frame."""
    path = os.path.join(SHOTS, name + ".png")
    iw, ih = PILImage.open(path).size
    h = w * ih / iw
    c.setFillColor(colors.HexColor("#DDE6F2")); c.setStrokeColor(EDGE); c.setLineWidth(1)
    c.roundRect(x, y_top - h - 12, w, h + 12, 6, fill=1, stroke=1)
    for i, col in enumerate(("#E5534B", "#E3B341", "#57AB5A")):
        c.setFillColor(colors.HexColor(col)); c.circle(x + 8 + i * 7, y_top - 6, 2.2, fill=1, stroke=0)
    c.drawImage(path, x + 1, y_top - 12 - h + 1, w - 2, h - 1)
    return y_top - h - 12


def logo(x, y, fname, mono, caption):
    path = os.path.join(ASSETS, fname)
    r = 36
    if os.path.exists(path):
        iw, ih = PILImage.open(path).size
        if iw / ih > 1.4:                        # wide logo that already contains the name: rounded badge
            bw = 170; bh = bw * ih / iw
            image(path, x - bw / 2, y + bh / 2 + 6, bw, bh, radius=10, border=colors.white)
            return
        c.drawImage(path, x - r, y - r, 2 * r, 2 * r, mask="auto", preserveAspectRatio=True)
    else:                                        # placeholder until the real logo file is added
        c.setFillColor(colors.white); c.setStrokeColor(BLUE); c.setLineWidth(2)
        c.circle(x, y, r, fill=1, stroke=1)
        c.setStrokeColor(TEAL); c.setLineWidth(1); c.circle(x, y, r - 5, fill=0, stroke=1)
        c.setFillColor(NAVY); c.setFont("Cal-B", 20); c.drawCentredString(x, y - 7, mono)
    c.setFillColor(NAVY); c.setFont("Cal-B", 10)
    for i, line in enumerate(caption):
        c.drawCentredString(x, y - r - 13 - i * 12, line)


def faculty_badge(x, y, line1="FACULTY OF", line2="COMPUTER SCIENCE", line3="Egyptian Chinese University"):
    """Text badge in the same size and colours as the ECU logo badge (used when no faculty logo file exists)."""
    bw, bh = 170, 61
    bx, by = x - bw / 2, y - bh / 2 + 6          # same box as the ECU badge
    c.saveState()
    pth = c.beginPath(); pth.roundRect(bx, by, bw, bh, 10); c.clipPath(pth, stroke=0, fill=0)
    c.linearGradient(bx, by, bx, by + bh, (colors.HexColor("#1F58BC"), colors.HexColor("#2F78DE")), extend=True)
    c.restoreState()
    c.setStrokeColor(colors.white); c.setLineWidth(1); c.roundRect(bx, by, bw, bh, 10, fill=0, stroke=1)
    # monitor icon with </>
    mx, my = bx + 10, by + 17
    c.setFillColor(colors.white); c.roundRect(mx, my, 36, 26, 3, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1F58BC")); c.rect(mx + 3, my + 3, 30, 20, fill=1, stroke=0)
    c.setFillColor(colors.white); c.rect(mx + 15, my - 6, 6, 6, fill=1, stroke=0)
    c.roundRect(mx + 8, my - 9, 20, 3.5, 1.5, fill=1, stroke=0)
    c.setFont("Cal-B", 11); c.drawCentredString(mx + 18, my + 9, "</>")
    tx = bx + 54
    c.setFillColor(colors.HexColor("#D6E4F8")); c.setFont("Cal-B", 8.5); c.drawString(tx, by + 44, line1)
    c.setFillColor(colors.white); c.setFont("Cal-B", 12.3); c.drawString(tx, by + 29, line2)
    c.setFillColor(colors.HexColor("#D6E4F8")); c.setFont("Cal-I", 8.5); c.drawString(tx, by + 14, line3)


def ticket_icon(x, y, w=74, h=46):
    """Project mark: a queue ticket with its number."""
    c.setFillColor(TEAL); c.roundRect(x, y, w, h, 7, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#E9F1FA"))
    c.circle(x, y + h / 2, 7, fill=1, stroke=0); c.circle(x + w, y + h / 2, 7, fill=1, stroke=0)
    c.setStrokeColor(colors.white); c.setDash(2, 2); c.setLineWidth(1)
    c.line(x + 20, y + 6, x + 20, y + h - 6); c.setDash()
    c.setFillColor(colors.white); c.setFont("Cal-B", 18); c.drawCentredString(x + 47, y + h / 2 - 6, "001")


def arch(x, y_top, w, h):
    """Simplified 3-layer architecture for the poster."""
    bands = [("PRESENTATION LAYER", ["Browser (desktop / mobile)", "Jinja2 + Bootstrap pages", "live.js (5 s refresh)"]),
             ("APPLICATION LAYER  \u2013  Flask (MVC + service layer)",
              ["Controllers (4 blueprints)", "Services: queue, admin, auth", "Models: User, Service, Ticket"]),
             ("DATA LAYER", ["SQLite database", "Unique constraints + indexes", "Conditional UPDATEs"])]
    bh = (h - 2 * 14) / 3
    for k, (name, comps) in enumerate(bands):
        by = y_top - k * (bh + 14)
        c.setFillColor(colors.HexColor("#EAF2FC")); c.setStrokeColor(EDGE); c.setLineWidth(0.9)
        c.roundRect(x, by - bh, w, bh, 7, fill=1, stroke=1)
        c.setFillColor(NAVY); c.setFont("Cal-B", 9.5); c.drawString(x + 8, by - 12, name)
        cw = (w - 16 - 2 * 8) / 3
        for m, comp in enumerate(comps):
            cx = x + 8 + m * (cw + 8)
            c.setFillColor(colors.white); c.setStrokeColor(BLUE); c.setLineWidth(0.8)
            c.roundRect(cx, by - bh + 7, cw, bh - 25, 5, fill=1, stroke=1)
            p = Paragraph(comp, ParagraphStyle("ac", fontName="Cal-B", fontSize=8.6, leading=10, alignment=1,
                                               textColor=INK))
            _, ph = p.wrap(cw - 8, 100)
            p.drawOn(c, cx + 4, by - bh + 7 + (bh - 25 - ph) / 2)
        if k < 2:                                      # arrows between layers (request down, response up)
            for ax, up in ((x + w * 0.42, False), (x + w * 0.58, True)):
                y0, y1 = by - bh, by - bh - 14
                c.setStrokeColor(NAVY); c.setLineWidth(1.2); c.line(ax, y0, ax, y1)
                tip, base = (y0, y0 - 5) if up else (y1, y1 + 5)
                p = c.beginPath(); p.moveTo(ax, tip); p.lineTo(ax - 3.5, base); p.lineTo(ax + 3.5, base); p.close()
                c.setFillColor(NAVY); c.drawPath(p, stroke=0, fill=1)
            lbl = "HTTP request / HTML + JSON" if k == 0 else "SQL through SQLAlchemy"
            c.setFillColor(colors.HexColor("#3C4B5C")); c.setFont("Cal-I", 8.5)
            c.drawString(x + w * 0.58 + 8, by - bh - 10, lbl)


# ------------------------------------------------------------------ background
c.saveState()
p = c.beginPath(); p.rect(0, 0, PW, PH); c.clipPath(p, stroke=0, fill=0)
c.linearGradient(0, 0, 0, PH, (colors.HexColor("#BCD3EE"), colors.HexColor("#F4F8FD")), extend=True)
c.restoreState()

# ------------------------------------------------------------------ header
if os.path.exists(os.path.join(ASSETS, "logo_left.png")):
    logo(M + 88, PH - 70, "logo_left.png", "CS", ["Faculty of", "Computer Science"])
else:
    faculty_badge(M + 88, PH - 70)
logo(PW - M - 88, PH - 70, "logo_right.png", "ECU", ["The Egyptian Chinese", "University"])
tw_ = stringWidth("USQMS", "Cal-B", 58)
tx = PW / 2 - (tw_ + 90) / 2
ticket_icon(tx, PH - 96)
c.setFillColor(BLUE); c.setFont("Cal-B", 58); c.drawString(tx + 90, PH - 92, "USQMS")
c.setFillColor(NAVY); c.setFont("Cal-B", 15)
c.drawCentredString(PW / 2, PH - 118, "University Student Queue Management System")

bw, bh = 500, 46
c.setFillColor(colors.white); c.setStrokeColor(BLUE); c.setLineWidth(1.3)
c.roundRect(PW / 2 - bw / 2, PH - 176, bw, bh, 8, fill=1, stroke=1)
para("A web application that replaces physical lines at university service counters with virtual tickets, "
     "live queue positions and \u201cit is your turn\u201d notifications.",
     PW / 2 - bw / 2 + 14, PH - 138, bw - 28,
     ParagraphStyle("tg", parent=item, fontSize=11, leading=14, alignment=1, textColor=NAVY))
names = ["%s (%s)" % t for t in TEAM]
c.setFillColor(NAVY); c.setFont("Cal", 10)
c.drawCentredString(PW / 2, PH - 196, "   •   ".join(names[:3]))
c.drawCentredString(PW / 2, PH - 209, "   •   ".join(names[3:]))

# ------------------------------------------------------------------ row 1: abstract / introduction
G = 16
y = PH - 236
h = 96 + X * 0.10
w2 = (IW - G) / 2
t = section(M, y, w2, h, 1, "Abstract")
para("USQMS is a web-based queue management system for university service offices. Students take a virtual "
     "ticket from any device, follow their position live and are told when it is their turn. Staff call, "
     "complete or skip tickets, and administrators manage services, staff accounts and assignments.",
     M + 14, t - 4, w2 - 28)
t = section(M + w2 + G, y, w2, h, 2, "Introduction")
para("Offices such as Student Affairs and the Finance Office serve hundreds of students a day. Physical lines "
     "are crowded and give no idea of the waiting time. USQMS moves the line online, so students can wait "
     "anywhere while the order stays fair and every ticket outcome is recorded.",
     M + w2 + G + 14, t - 4, w2 - 28)

# ------------------------------------------------------------------ row 2: problem / solution / phones
y -= h + 20 + X * 0.02
h = 140 + X * 0.22
w3 = 262
t = section(M, y, w3, h, 3, "Problem Statement")
marks(["Crowding around service counters", "No idea of position or waiting time",
       "Leaving the line means losing your place", "Order kept by hand at the counter",
       "No record of who was served or skipped"], M + 16, t - 2, w3 - 26, "box", gap=6 + X * 0.035)
x2 = M + w3 + G
t = section(x2, y, w3, h, 4, "Proposed Solution")
marks(["Virtual daily tickets (001, 002, ...)", "Live position, refreshed every 5 s",
       "“It is your turn!” notice", "One-click Call / Complete / Skip",
       "Role-based access: Student, Staff, Admin"], x2 + 16, t - 2, w3 - 26, "check", gap=6 + X * 0.035)
x3 = x2 + w3 + G
rest = PW - M - x3
fw = phone("04m_student_ticket_mobile", x3 + 8, y + 4, h + 4)
phone("07m_staff_queue_mobile", x3 + rest - fw - 8, y + 4, h + 4)

# ------------------------------------------------------------------ row 3: architecture / technology stack
y -= h + 20 + X * 0.02
h = 188 + X * 0.22
wa = 400
t = section(M, y, wa, h, 5, "System Architecture")
arch(M + 12, t - 2, wa - 24, h - 34)

xt = M + wa + G
wt = PW - M - xt
t = section(xt, y, wt, h, 6, "Technology Stack", boxed=False)
tiles = [("BACKEND", "Python 3.12", "Flask 3.1"), ("DATABASE", "SQLite", "SQLAlchemy 2.0"),
         ("FRONTEND", "HTML + Jinja2", "Bootstrap 5.3"), ("TESTING", "pytest", "42 automated tests"),
         ("TOOLS", "VS Code", "Git + GitHub"), ("MANAGEMENT", "Jira", "3 sprints, 19 issues")]
cols, tg = 3, 12
tw2 = (wt - (cols - 1) * tg) / cols
th = 70 + X * 0.08
off = (th - 70) / 2
for i, (head, a, b) in enumerate(tiles):
    tx2 = xt + (i % cols) * (tw2 + tg)
    ty = t - 6 - (i // cols) * (th + 12)
    c.setFillColor(colors.white); c.setStrokeColor(EDGE); c.setLineWidth(1)
    c.roundRect(tx2, ty - th, tw2, th, 8, fill=1, stroke=1)
    c.setFillColor(BLUE); c.roundRect(tx2, ty - 24, tw2, 24, 8, fill=1, stroke=0)
    c.rect(tx2, ty - 24, tw2, 10, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("Cal-B", 11); c.drawCentredString(tx2 + tw2 / 2, ty - 16, head)
    c.setFillColor(NAVY); c.setFont("Cal-B", 12.5); c.drawCentredString(tx2 + tw2 / 2, ty - 42 - off, a)
    c.setFillColor(colors.HexColor("#4A5A6C")); c.setFont("Cal", 10.5); c.drawCentredString(tx2 + tw2 / 2, ty - 57 - off, b)

# ------------------------------------------------------------------ row 4: features / screenshot / results
y -= h + 20 + X * 0.02
h = 160 + X * 0.20
wf = 236
t = section(M, y, wf, h, 7, "Key Features")
marks(["Role-based login", "Join a queue in one click", "Live ticket position",
       "Call / Complete / Skip", "Open and close services", "Staff accounts and assignments"],
      M + 16, t - 2, wf - 26, "ring", gap=5 + X * 0.03)
wr = 272
xr = PW - M - wr
xm = M + wf + G
wm = xr - G - xm
image(os.path.join(SHOTS, "07_staff_queue.png"), xm, y - 6, wm, h - 12, radius=12)
t = section(xr, y, wr, h, 8, "Results")
res = [("5 working, tested modules", "#F0A020"), ("42 / 42 automated tests pass", "#2E9E5B"),
       ("Unique numbers under simultaneous joins", "#1E63B5"), ("< 35 ms slowest page (200 tickets)", "#7B4FC2"),
       ("Live refresh within 5 seconds", "#1BA6B8"), ("Hashed passwords, CSRF, role checks", "#D9534F")]
ry = t - 4
for text, col in res:
    c.setFillColor(colors.HexColor(col)); c.circle(xr + 24, ry - 6, 8.5, fill=1, stroke=0)
    tick(xr + 19.5, ry - 10.5, 9, colors.white, 1.6)
    c.setFillColor(INK); c.setFont("Cal-B", 10.6); c.drawString(xr + 40, ry - 9.5, text)
    ry -= 22.5 + X * 0.03

# ------------------------------------------------------------------ row 5: screenshot strip
y -= h + 18 + X * 0.02
shots = [("01_login", "Login"), ("03_student_services", "Student: services"),
         ("05_student_ticket_your_turn", "Student: it is your turn"), ("09_admin_services", "Admin: services")]
sg = 14
sw = (IW - 3 * sg) / 4
for i, (n, lab) in enumerate(shots):
    sx = M + i * (sw + sg)
    yb = browser(n, sx, y, sw)
    para(lab, sx, yb - 3, sw, cap)
y = yb - 32

# ------------------------------------------------------------------ row 6: future work / conclusion / QR
h = y - M
wfw = 232
t = section(M, y, wfw, h, 9, "Future Work")
marks(["SMS / e-mail alerts", "Estimated waiting time", "Several counters per service",
       "Statistics for administrators"], M + 16, t - 2, wfw - 26, "check", gap=3 + X * 0.05,
      style=ParagraphStyle("fw", parent=item, fontSize=10.2, leading=12.4))
wq = 262
xq = PW - M - wq
xc = M + wfw + G
wc = xq - G - xc
t = section(xc, y, wc, h, 10, "Conclusion")
para("USQMS meets all 29 functional requirements with five working modules on a layered MVC architecture. "
     "Database constraints keep the queue fair even under simultaneous requests, and every requirement is "
     "covered by an automated test.", xc + 14, t - 2, wc - 28)
c.setFillColor(colors.white); c.setStrokeColor(EDGE); c.setLineWidth(1.3)
c.roundRect(xq, y - h, wq, h, 14, fill=1, stroke=1)
c.setFillColor(NAVY); c.setFont("Cal-B", 11.5)
c.drawCentredString(xq + wq / 2, y - 15, "SCAN FOR THE DEMO VIDEOS")
qs = min(h - 42, (wq - 40) / 2)
for k, (lab, url) in enumerate(VIDEOS):
    q = qr.QrCodeWidget(url, barBorder=0)
    b0, b1, b2, b3 = q.getBounds()
    qx = xq + 12 + k * (qs + 12) + ((wq - 24 - 2 * qs - 12) / 2)
    dq = Drawing(qs, qs, transform=[qs / (b2 - b0), 0, 0, qs / (b3 - b1), 0, 0]); dq.add(q)
    renderPDF.draw(dq, c, qx, y - 21 - qs)
    c.setFillColor(BLUE); c.roundRect(qx, y - h + 5, qs, 14, 3, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("Cal-B", 9.5)
    c.drawCentredString(qx + qs / 2, y - h + 9, lab)

c.showPage(); c.save()
print("wrote", OUT)
