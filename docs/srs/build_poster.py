"""Build the A3 project poster:  cd docs/srs ; ..\\..\\.venv\\Scripts\\python build_poster.py"""
import os

from PIL import Image as PILImage
from reportlab.graphics import renderPDF
from reportlab.lib.pagesizes import A3
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

import diagrams2 as dg
from kit import BLUE, GRID, HEAD, NAVY, colors

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
SHOTS = os.path.join(DOCS, "screenshots")
OUT = os.path.join(DOCS, "USQMS_Poster_A3.pdf")

PW, PH = A3
M = 36                                # page margin
LIGHT = colors.HexColor("#F3F6FB")
ACCENT = colors.HexColor("#E8A33D")

body = ParagraphStyle("b", fontName="Cal", fontSize=12, leading=15.2, textColor=colors.HexColor("#222222"))
bul = ParagraphStyle("bul", parent=body, leftIndent=12, bulletIndent=0)
capt = ParagraphStyle("c", parent=body, fontName="Cal-I", fontSize=10.5, leading=13, alignment=1,
                      textColor=colors.HexColor("#555555"))

c = canvas.Canvas(OUT, pagesize=A3)
c.setTitle("USQMS – Project Poster")


def para(text, x, y_top, w, style=body):
    p = Paragraph(text, style)
    _, h = p.wrap(w, 2000)
    p.drawOn(c, x, y_top - h)
    return y_top - h


def bullets(items, x, y, w, gap=3):
    for it in items:
        y = para(it, x, y, w, ParagraphStyle("bb", parent=bul, bulletText="•")) - gap
    return y


def panel(x, y_top, w, h, title):
    c.setFillColor(LIGHT); c.setStrokeColor(GRID); c.setLineWidth(0.8)
    c.roundRect(x, y_top - h, w, h, 8, fill=1, stroke=1)
    c.setFillColor(BLUE); c.roundRect(x, y_top - 30, w, 30, 8, fill=1, stroke=0)
    c.rect(x, y_top - 30, w, 12, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("Cal-B", 16); c.drawString(x + 14, y_top - 21, title)
    return y_top - 44


def image(name, x, y_top, w, border=True):
    path = os.path.join(SHOTS, name + ".png")
    iw, ih = PILImage.open(path).size
    h = w * ih / iw
    c.drawImage(path, x, y_top - h, w, h)
    if border:
        c.setStrokeColor(GRID); c.setLineWidth(0.8); c.rect(x, y_top - h, w, h)
    return y_top - h


def drawing(d, x, y_top, w):
    s = w / d.width
    c.saveState(); c.translate(x, y_top - d.height * s); c.scale(s, s)
    renderPDF.draw(d, c, 0, 0); c.restoreState()
    return y_top - d.height * s


# ------------------------------------------------------------------ header
c.setFillColor(NAVY); c.rect(0, PH - 152, PW, 152, fill=1, stroke=0)
c.setFillColor(ACCENT); c.rect(0, PH - 158, PW, 6, fill=1, stroke=0)
c.setFillColor(colors.white)
c.setFont("Cal-B", 40); c.drawCentredString(PW / 2, PH - 48, "University Student Queue Management System")
c.setFont("Cal", 19); c.drawCentredString(PW / 2, PH - 75,
                                          "No more standing in line: take a virtual ticket and get told when it is your turn")
TEAM = [("Sameh Hassan Rafet", "692400159"), ("Yassin Amr Kotb", "692400629"),
        ("Yousef Mohamed Sayed", "692400265"), ("Youssef Mohsen Khairy", "622500010"),
        ("Khaled Tokal Ali", "622500011"), ("Yassin Zakaria Farouk", "692400164")]
names = ["%s (%s)" % t for t in TEAM]
c.setFont("Cal-B", 13)
c.drawCentredString(PW / 2, PH - 100, "   \u2022   ".join(names[:3]))
c.drawCentredString(PW / 2, PH - 118, "   \u2022   ".join(names[3:]))
c.setFillColor(colors.HexColor("#C9D6EA")); c.setFont("Cal", 12)
c.drawCentredString(PW / 2, PH - 140, "Software Engineering  \u2022  The Egyptian Chinese University")

col_w = (PW - 3 * M) / 2
L, R = M, 2 * M + col_w
top = PH - 176

# ------------------------------------------------------------------ problem / solution
h1 = 152
y = panel(L, top, col_w, h1, "The Problem")
bullets(["Students crowd around service counters, often for a long time.",
         "Nobody knows their position in the line or how long the wait will be.",
         "Leaving the line means losing your place.",
         "Staff have no record of who was served, skipped or left."], L + 14, y, col_w - 28)
y = panel(R, top, col_w, h1, "Our Solution")
bullets(["Students join a service queue online and get a daily ticket number (001, 002, ...).",
         "Their page shows the number being served and how many tickets are ahead, updated every 5 s.",
         "Staff call, complete or skip tickets with one click.",
         "Admins manage services, staff accounts and assignments."], R + 14, y, col_w - 28)

# ------------------------------------------------------------------ architecture + features
top2 = top - h1 - 20
h2 = 346
y = panel(L, top2, col_w, h2, "Architecture: MVC + Service Layer")
d = dg.architecture()
s = min((col_w - 28) / d.width, (h2 - 80) / d.height)
dx = L + (col_w - d.width * s) / 2
drawing(d, dx, y, d.width * s)
para("Browser → Flask blueprints (controllers) → service layer (business rules) → "
     "SQLAlchemy models → SQLite", L + 14, top2 - h2 + 34, col_w - 28, capt)

y = panel(R, top2, col_w, h2, "Features and Technology")
y = bullets(["<b>M1 Authentication</b>: role-based login (student, staff, admin), 30-minute sessions",
             "<b>M2 Student queue</b>: join, live position, “It is your turn!” notice, cancel",
             "<b>M3 Staff operations</b>: call next, complete, skip; only for assigned services",
             "<b>M4 Service management</b>: create, edit, open and close services",
             "<b>M5 Staff management</b>: accounts, service assignments, deactivation"], R + 14, y, col_w - 28)
y -= 8
c.setStrokeColor(GRID); c.line(R + 14, y, R + col_w - 14, y); y -= 10
techs = [("Python 3.12 + Flask 3.1", "web framework"), ("SQLAlchemy 2.0 + SQLite", "data and constraints"),
         ("Jinja2 + Bootstrap 5.3", "responsive UI"), ("pytest", "42 automated tests")]
bw = (col_w - 28 - 10) / 2
for i, (t, sub) in enumerate(techs):
    bx = R + 14 + (i % 2) * (bw + 10); by = y - (i // 2) * 46
    c.setFillColor(HEAD); c.setStrokeColor(GRID); c.roundRect(bx, by - 40, bw, 40, 6, fill=1, stroke=1)
    c.setFillColor(NAVY); c.setFont("Cal-B", 13); c.drawCentredString(bx + bw / 2, by - 18, t)
    c.setFillColor(colors.HexColor("#555555")); c.setFont("Cal", 11); c.drawCentredString(bx + bw / 2, by - 32, sub)
y -= 2 * 46 + 4
para("<b>Design patterns:</b> Factory Method (create_app), Decorator (role_required), "
     "Facade (queue_service), Singleton (db).", R + 14, y, col_w - 28)

# ------------------------------------------------------------------ screenshots
top3 = top2 - h2 - 20
h3 = 214
inner = PW - 2 * M
y = panel(M, top3, inner, h3, "The Application")
gap = 14
mw, mh = PILImage.open(os.path.join(SHOTS, "04m_student_ticket_mobile.png")).size
mob_w = (h3 - 44 - 34) * mw / mh
sw = (inner - 28 - mob_w - 3 * gap) / 3
x = M + 14
for name, label in [("03_student_services", "Student: available services"),
                    ("07_staff_queue", "Staff: serving the queue"),
                    ("09_admin_services", "Admin: managing services")]:
    yb = image(name, x, y, sw)
    para(label, x, yb - 4, sw, capt)
    x += sw + gap
yb = image("04m_student_ticket_mobile", x, y, mob_w)
para("Mobile: my ticket", x - 10, yb - 4, mob_w + 20, capt)

# ------------------------------------------------------------------ results
top4 = top3 - h3 - 20
h4 = top4 - 60
y = panel(M, top4, inner, h4, "Results")
stats = [("5", "working modules"), ("42 / 42", "tests passing"), ("29 + 12", "functional / non-functional reqs"),
         ("< 35 ms", "slowest page with 200 tickets")]
sw4 = (inner - 28 - 3 * 12) / 4
for i, (big, small_) in enumerate(stats):
    bx = M + 14 + i * (sw4 + 12)
    c.setFillColor(colors.white); c.setStrokeColor(GRID); c.roundRect(bx, y - 70, sw4, 70, 6, fill=1, stroke=1)
    c.setFillColor(BLUE); c.setFont("Cal-B", 28); c.drawCentredString(bx + sw4 / 2, y - 36, big)
    c.setFillColor(colors.HexColor("#555555")); c.setFont("Cal", 12); c.drawCentredString(bx + sw4 / 2, y - 56, small_)
y -= 86
para("<b>Safe under load:</b> database constraints guarantee unique ticket numbers, one active ticket per "
     "student and one Serving ticket per counter, even when requests arrive at the same moment.  "
     "<b>Secure:</b> hashed passwords, CSRF tokens, and role checks on every request.  "
     "<b>Future work:</b> SMS/e-mail alerts, waiting-time estimates, statistics for administrators.",
     M + 14, y, inner - 28)

# ------------------------------------------------------------------ footer
c.setFillColor(NAVY); c.rect(0, 0, PW, 40, fill=1, stroke=0)
c.setFillColor(colors.white); c.setFont("Cal", 12)
c.drawCentredString(PW / 2, 15, "USQMS  •  Software Engineering Project, Phase 2  •  Flask • SQLAlchemy • Bootstrap")
c.showPage(); c.save()
print("wrote", OUT)
