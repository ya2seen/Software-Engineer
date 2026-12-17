"""Phase 2 diagrams: ERD, class diagrams, architecture, sequence, communication, object."""
import math

from reportlab.graphics.shapes import Circle, Line, Polygon, PolyLine, Rect, String
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics

from kit import ACT, BLUE, HEAD, NAVY, W, Dia

INK = colors.HexColor("#222222")
GREY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#F7F9FC")
ENT = colors.HexColor("#2E5C8A")


# =============================================================================== helpers
def _line(D, pts, dash=None, width=0.9, color=INK):
    flat = []
    for x, y in pts:
        flat += [x, D.Y(y)]
    D.d.add(PolyLine(flat, strokeColor=color, strokeWidth=width, strokeDashArray=dash))


def _head(D, p_from, p_to, kind="filled", color=INK):
    """Arrow head at p_to. kind: filled | open | triangle | diamond."""
    (x1, y1), (x2, y2) = p_from, p_to
    a = math.atan2(D.Y(y2) - D.Y(y1), x2 - x1)
    X, Y = x2, D.Y(y2)
    L, s = (10, 0.45) if kind == "triangle" else (7, 0.42)
    p1 = (X - L * math.cos(a - s), Y - L * math.sin(a - s))
    p2 = (X - L * math.cos(a + s), Y - L * math.sin(a + s))
    if kind == "filled":
        D.d.add(Polygon([X, Y, *p1, *p2], fillColor=color, strokeColor=None))
    elif kind == "triangle":
        D.d.add(Polygon([X, Y, *p1, *p2], fillColor=colors.white, strokeColor=color, strokeWidth=0.9))
    elif kind == "open":
        D.d.add(PolyLine([*p1, X, Y, *p2], strokeColor=color, strokeWidth=0.9))


def arrow(D, pts, kind="filled", dash=None, label=None, lpos=None, anchor="middle", size=7.5):
    _line(D, pts, dash)
    _head(D, pts[-2], pts[-1], kind)
    if label:
        D.text(lpos[0], lpos[1], label, size, "Cal-I", anchor, GREY)


def tw(text, size, font="Cal"):
    return pdfmetrics.stringWidth(text, font, size)


def class_box(D, x, y, w, name, attrs=(), ops=(), stereo=None, abstract=False, fill=HEAD, size=7.5,
              show_empty=True):
    """UML class box with top-left corner at (x, y). Returns (x0, y0, x1, y1)."""
    lh = size + 3.2
    head_h = 17 + (9 if stereo else 0)
    a_h = (len(attrs) * lh + 6) if (attrs or show_empty) else 0
    o_h = (len(ops) * lh + 6) if (ops or show_empty) else 0
    h = head_h + a_h + o_h
    D.d.add(Rect(x, D.Y(y + h), w, h, fillColor=colors.white, strokeColor=INK, strokeWidth=0.9))
    D.d.add(Rect(x, D.Y(y + head_h), w, head_h, fillColor=fill, strokeColor=INK, strokeWidth=0.9))
    cy = y + 12
    if stereo:
        D.text(x + w / 2, cy - 1, f"«{stereo}»", size - 0.5, "Cal", "middle", GREY)
        cy += 9
    D.text(x + w / 2, cy, name, size + 1, "Cal-BI" if abstract else "Cal-B", "middle", INK)
    yy = y + head_h
    if attrs or show_empty:
        for i, a in enumerate(attrs):
            D.text(x + 5, yy + 3 + (i + 1) * lh - 2.5, a, size, "Cal", "start", INK)
        yy += a_h
        if ops or show_empty:
            D.d.add(Line(x, D.Y(yy), x + w, D.Y(yy), strokeColor=INK, strokeWidth=0.9))
    for i, o in enumerate(ops):
        D.text(x + 5, yy + 3 + (i + 1) * lh - 2.5, o, size, "Cal", "start", INK)
    return (x, y, x + w, y + h)


def package(D, x, y, w, h, name, fill=LIGHT):
    tab_w = tw(name, 8.5, "Cal-B") + 14
    D.d.add(Rect(x, D.Y(y + 14), tab_w, 14, fillColor=HEAD, strokeColor=GREY, strokeWidth=0.8))
    D.d.add(Rect(x, D.Y(y + 14 + h), w, h, fillColor=fill, strokeColor=GREY, strokeWidth=0.8))
    D.text(x + 7, y + 10.5, name, 8.5, "Cal-B", "start", NAVY)


def box(D, x, y, w, h, title, lines=(), fill=ACT, stroke=BLUE, size=8, tsize=9, rounded=4):
    D.d.add(Rect(x, D.Y(y + h), w, h, rx=rounded, ry=rounded, fillColor=fill, strokeColor=stroke,
                 strokeWidth=0.9))
    D.text(x + w / 2, y + 13, title, tsize, "Cal-B", "middle", NAVY)
    for i, l in enumerate(lines):
        D.text(x + w / 2, y + 25 + i * (size + 2.5), l, size, "Cal", "middle", INK)


def mult(D, x, y, t, anchor="middle"):
    D.text(x, y, t, 7.5, "Cal", anchor, INK)


# =============================================================================== ERD
def _crow(D, p, d, many, zero):
    """Crow's-foot end at point p (on the entity edge); d = unit vector pointing out of entity."""
    x, y = p
    dx, dy = d
    nx, ny = -dy, dx
    if many:
        base = (x + dx * 10, y + dy * 10)
        for k in (-5, 0, 5):
            _line(D, [base, (x + nx * k, y + ny * k)])
    else:
        for off in (5, 9):
            c = (x + dx * off, y + dy * off)
            _line(D, [(c[0] + nx * 5, c[1] + ny * 5), (c[0] - nx * 5, c[1] - ny * 5)])
    if zero:
        c = (x + dx * 15, y + dy * 15)
        D.d.add(Circle(c[0], D.Y(c[1]), 3.2, fillColor=colors.white, strokeColor=INK, strokeWidth=0.9))
    elif many:
        c = (x + dx * 14, y + dy * 14)
        _line(D, [(c[0] + nx * 5, c[1] + ny * 5), (c[0] - nx * 5, c[1] - ny * 5)])


def entity(D, x, y, w, name, rows):
    rh, hh = 14, 18
    h = hh + len(rows) * rh + 4
    D.d.add(Rect(x, D.Y(y + h), w, h, fillColor=colors.white, strokeColor=INK, strokeWidth=0.9))
    D.d.add(Rect(x, D.Y(y + hh), w, hh, fillColor=ENT, strokeColor=INK, strokeWidth=0.9))
    D.text(x + w / 2, y + 12.5, name, 9.5, "Cal-B", "middle", colors.white)
    for i, (key, col, typ) in enumerate(rows):
        yy = y + hh + (i + 1) * rh - 3
        D.text(x + 5, yy, key, 7.5, "Cal-B", "start", INK)
        D.text(x + 40, yy, col, 8.5, "Cal", "start", INK)
        D.text(x + w - 5, yy, typ, 7.5, "Cal", "end", GREY)
    return (x, y, x + w, y + h)


def erd():
    D = Dia(W, 300)
    entity(D, 5, 15, 180, "USERS", [
        ("PK", "user_id", "INTEGER"), ("", "name", "VARCHAR(100)"), ("UQ", "email", "VARCHAR(120)"),
        ("", "password_hash", "VARCHAR(255)"), ("", "role", "VARCHAR(10)"), ("", "is_active", "BOOLEAN")])
    entity(D, 320, 15, 180, "TICKETS", [
        ("PK", "ticket_id", "INTEGER"), ("FK", "student_id", "INTEGER"), ("FK", "service_id", "INTEGER"),
        ("", "daily_number", "INTEGER"), ("", "queue_date", "DATE"), ("", "status", "VARCHAR(10)"),
        ("", "created_at", "DATETIME")])
    entity(D, 5, 205, 180, "SERVICES", [
        ("PK", "service_id", "INTEGER"), ("UQ", "service_name", "VARCHAR(100)"),
        ("", "description", "VARCHAR(255)"), ("", "is_open", "BOOLEAN")])
    entity(D, 205, 150, 150, "STAFF_SERVICE", [
        ("PK,FK", "staff_id", "INTEGER"), ("PK,FK", "service_id", "INTEGER")])
    # USERS 1 --- 0..* TICKETS  (student owns)
    _line(D, [(185, 55), (320, 55)])
    _crow(D, (185, 55), (1, 0), False, False)
    _crow(D, (320, 55), (-1, 0), True, True)
    D.text(252, 50, "owns (student)", 8, "Cal-I", "middle", GREY)
    # USERS 1 --- 0..* STAFF_SERVICE
    _line(D, [(150, 123), (150, 175), (205, 175)])
    _crow(D, (150, 123), (0, 1), False, False)
    _crow(D, (205, 175), (-1, 0), True, True)
    D.text(156, 145, "is assigned (staff)", 8, "Cal-I", "start", GREY)
    # SERVICES 1 --- 0..* STAFF_SERVICE
    _line(D, [(185, 225), (280, 225), (280, 200)])
    _crow(D, (185, 225), (1, 0), False, False)
    _crow(D, (280, 200), (0, 1), True, True)
    D.text(286, 222, "has staff", 8, "Cal-I", "start", GREY)
    # SERVICES 1 --- 0..* TICKETS
    _line(D, [(185, 262), (410, 262), (410, 137)])
    _crow(D, (185, 262), (1, 0), False, False)
    _crow(D, (410, 137), (0, 1), True, True)
    D.text(300, 257, "has (queue)", 8, "Cal-I", "middle", GREY)
    return D.d


# =============================================================================== domain classes
def domain_class():
    D = Dia(W, 360)
    u = class_box(D, 10, 15, 205, "User",
                  ["- user_id : int", "- name : str", "- email : str", "- password_hash : str",
                   "- role : Role", "- is_active : bool"],
                  ["+ set_password(password : str) : None", "+ check_password(password : str) : bool",
                   "+ is_assigned_to(service : Service) : bool"])
    s = class_box(D, 300, 15, 195, "Service",
                  ["- service_id : int", "- service_name : str", "- description : str", "- is_open : bool"], [])
    t = class_box(D, 150, 222, 200, "Ticket",
                  ["- ticket_id : int", "- daily_number : int", "- queue_date : date",
                   "- status : TicketStatus", "- created_at : datetime"],
                  ["+ display_number() : str", "+ is_active() : bool"])
    r = class_box(D, 10, 250, 100, "Role", ["STUDENT", "STAFF", "ADMIN"], [], stereo="enumeration",
                  show_empty=False)
    ts = class_box(D, 385, 240, 110, "TicketStatus", ["WAITING", "SERVING", "COMPLETED", "CANCELLED", "SKIPPED"],
                   [], stereo="enumeration", show_empty=False)
    # User *--* Service  (staff assignment)
    _line(D, [(215, 50), (300, 50)])
    mult(D, 222, 46, "0..*", "start"); mult(D, 293, 46, "0..*", "end")
    D.text(257, 62, "assigned to", 7.5, "Cal-I", "middle", GREY)
    # User 1 -- 0..* Ticket
    _line(D, [(190, u[3]), (190, t[1])])
    mult(D, 194, u[3] + 10, "1", "start"); mult(D, 194, t[1] - 4, "0..*", "start")
    D.text(186, (u[3] + t[1]) / 2 + 3, "owns", 7.5, "Cal-I", "end", GREY)
    # Service 1 -- 0..* Ticket
    _line(D, [(320, s[3]), (320, t[1])])
    mult(D, 324, s[3] + 10, "1", "start"); mult(D, 324, t[1] - 4, "0..*", "start")
    D.text(316, (s[3] + t[1]) / 2 + 3, "has", 7.5, "Cal-I", "end", GREY)
    # dependencies on enums
    arrow(D, [(60, u[3]), (60, r[1])], "open", dash=[3, 2])
    arrow(D, [(t[2], 290), (ts[0], 290)], "open", dash=[3, 2])
    return D.d


# =============================================================================== architecture
def architecture():
    D = Dia(W, 470)
    tiers = [(15, 100, "Presentation tier"), (125, 330, "Application tier (Flask)"),
             (345, 455, "Data tier")]
    for y0, y1, name in tiers:
        D.d.add(Rect(0, D.Y(y1), W, y1 - y0, fillColor=LIGHT, strokeColor=colors.HexColor("#B8C7DA"),
                     strokeWidth=0.8, strokeDashArray=[4, 3]))
        D.text(8, y0 + 12, name, 8.5, "Cal-B", "start", NAVY)
    box(D, 120, 25, 264, 64, "Web browser (desktop / mobile)",
        ["HTML pages styled with Bootstrap 5 (responsive)", "live.js polls a JSON endpoint every 5 s"])
    # flask
    box(D, 20, 145, 464, 26, "Front controller: Flask routing + before_request (session, CSRF, user)",
        fill=colors.HexColor("#FFF4D6"), stroke=colors.HexColor("#C9A227"), tsize=8.5)
    box(D, 20, 185, 300, 56, "CONTROLLER - blueprints",
        ["auth  |  student  |  staff  |  admin", "@role_required decorators guard every route"])
    box(D, 334, 185, 150, 56, "VIEW - Jinja2 templates", ["base.html + 11 page templates", "static: style.css, live.js"])
    box(D, 20, 255, 300, 56, "SERVICE layer (business rules)",
        ["auth_service  |  queue_service  |  admin_service", "QueueError, AccessDenied, ValidationError"])
    box(D, 334, 255, 150, 56, "MODEL - SQLAlchemy ORM", ["User, Service, Ticket", "Role, TicketStatus"])
    box(D, 120, 365, 264, 74, "SQLite database (instance/usqms.db)",
        ["tables: users, services, staff_service, tickets", "UNIQUE(service_id, queue_date, daily_number)",
         "partial unique indexes: one active ticket / one Serving"],
        fill=colors.HexColor("#E8F3EC"), stroke=colors.HexColor("#3C8D5A"))
    # arrows
    arrow(D, [(220, 89), (220, 145)], label="HTTP request (form POST / GET)", lpos=(214, 120), anchor="end")
    arrow(D, [(290, 145), (290, 89)], label="HTML page / JSON", lpos=(296, 120), anchor="start")
    arrow(D, [(170, 171), (170, 185)])
    arrow(D, [(320, 213), (334, 213)])
    D.text(327, 207, "", 7)
    arrow(D, [(170, 241), (170, 255)])
    arrow(D, [(320, 283), (334, 283)])
    arrow(D, [(409, 311), (409, 330), (300, 330), (300, 365)], label="SQL via ORM", lpos=(306, 352),
          anchor="start")
    D.text(176, 251, "calls", 7, "Cal-I", "start", GREY)
    return D.d


# =============================================================================== implementation (MVC) classes
def impl_class():
    D = Dia(W, 595)
    # Controller package
    package(D, 0, 0, W, 150, "controller  (app/controllers)")
    class_box(D, 8, 22, 112, "auth", [], ["+ index()", "+ login()", "+ logout()"], stereo="blueprint",
              size=7, show_empty=False)
    class_box(D, 126, 22, 116, "student", [], ["+ services()", "+ join(service_id)", "+ ticket()",
                                              "+ ticket_status()", "+ cancel(ticket_id)"],
              stereo="blueprint", size=7, show_empty=False)
    class_box(D, 248, 22, 118, "staff", [], ["+ dashboard()", "+ queue(service_id)", "+ queue_status(service_id)",
                                            "+ call_next(service_id)", "+ complete(service_id)",
                                            "+ skip(service_id)"], stereo="blueprint", size=7, show_empty=False)
    class_box(D, 372, 22, 126, "admin", [], ["+ dashboard()", "+ services()", "+ service_new()",
                                            "+ service_edit(service_id)", "+ service_toggle(service_id)",
                                            "+ staff()", "+ staff_new()", "+ staff_edit(user_id)",
                                            "+ staff_toggle(user_id)"],
              stereo="blueprint", size=7, show_empty=False)
    # View package
    package(D, 0, 200, 150, 170, "view  (app/templates)")
    views = ["base.html", "auth/login.html", "student/services.html", "student/ticket.html",
             "staff/dashboard.html", "staff/queue.html", "admin/dashboard.html", "admin/services.html",
             "admin/service_form.html", "admin/staff.html", "admin/staff_form.html", "errors/error.html",
             "static/js/live.js"]
    for i, v in enumerate(views):
        yy = 222 + i * 12
        D.d.add(Rect(10, D.Y(yy + 10), 130, 10, fillColor=colors.white, strokeColor=GREY, strokeWidth=0.5))
        D.text(14, yy + 7.6, v, 7, "Cal", "start", INK)
    # Service package
    package(D, 168, 200, W - 182, 170, "service  (app/services)")
    class_box(D, 176, 222, 96, "auth_service", [], ["+ authenticate(email, pw)"], stereo="module", size=7,
              show_empty=False)
    class_box(D, 176, 278, 96, "QueueError", ["+ category : str"], [], stereo="exception", size=7, show_empty=False)
    class_box(D, 176, 330, 96, "AccessDenied", [], [], stereo="exception", size=7, show_empty=False)
    class_box(D, 278, 222, 112, "queue_service", [],
              ["+ join_queue(student, sid)", "+ cancel_ticket(student, tid)", "+ ticket_status(ticket)",
               "+ tickets_ahead(ticket)", "+ open_services_with_counts()", "+ require_assignment(staff, sid)",
               "+ queue_snapshot(service)", "+ call_next(staff, sid)", "+ finish_ticket(staff, sid, outcome)",
               "+ close_previous_days()"], stereo="module", size=7, show_empty=False)
    class_box(D, 394, 222, 92, "admin_service", [],
              ["+ create_service(...)", "+ update_service(...)", "+ toggle_service(s)",
               "+ create_staff(...)", "+ update_staff(...)", "+ toggle_staff_active(u)",
               "+ dashboard_stats()"], stereo="module", size=7, show_empty=False)
    class_box(D, 394, 330, 92, "ValidationError", [], [], stereo="exception", size=7, show_empty=False)
    # Model package
    package(D, 0, 412, 330, 176, "model  (app/models)")
    class_box(D, 8, 434, 104, "User", ["user_id, name, email", "password_hash, role", "is_active"],
              ["+ set_password(pw)", "+ check_password(pw)", "+ is_assigned_to(s)"], stereo="db.Model", size=7)
    class_box(D, 120, 434, 96, "Service", ["service_id, service_name", "description, is_open"], [],
              stereo="db.Model", size=7, show_empty=False)
    class_box(D, 224, 434, 100, "Ticket", ["ticket_id, student_id", "service_id, daily_number",
                                           "queue_date, status", "created_at"],
              ["+ display_number", "+ is_active"], stereo="db.Model", size=7)
    class_box(D, 120, 520, 96, "staff_service", ["staff_id, service_id"], [], stereo="table", size=7,
              show_empty=False)
    class_box(D, 224, 548, 48, "Role", [], [], stereo="enum", size=7, show_empty=False)
    class_box(D, 276, 548, 50, "TicketStatus", [], [], stereo="enum", size=6.5, show_empty=False)
    # Utils + app
    package(D, 348, 412, W - 348, 176, "utils  +  app")
    class_box(D, 356, 434, 142, "security", [], ["+ login_required(view)", "+ role_required(*roles)",
                                                "+ load_current_user()", "+ home_url_for(user)",
                                                "+ csrf_field() / check_csrf()"], stereo="module", size=7,
              show_empty=False)
    class_box(D, 356, 530, 142, "app (factory)", [], ["+ create_app(config) : Flask"], stereo="module", size=7,
              show_empty=False)
    # package dependencies
    arrow(D, [(60, 165), (60, 200)], "open", dash=[4, 2], label="«render»", lpos=(66, 186), anchor="start")
    arrow(D, [(300, 165), (300, 200)], "open", dash=[4, 2], label="«call»", lpos=(306, 186), anchor="start")
    arrow(D, [(250, 385), (250, 412)], "open", dash=[4, 2], label="«use»", lpos=(256, 401), anchor="start")
    _line(D, [(490, 165), (490, 186)], dash=[4, 2])
    arrow(D, [(490, 186), (W - 4, 186), (W - 4, 412)], "open", dash=[4, 2])
    D.text(W - 8, 398, "«use» decorators", 7.5, "Cal-I", "end", GREY)
    return D.d


# =============================================================================== sequence diagrams
class Seq:
    """Sequence-diagram builder. Calls are recorded, then drawn once the height is known."""

    def __init__(self, parts, width=W, top=8, gap=None):
        self.parts = parts          # list of (label, is_actor)
        n = len(parts)
        margin = 44
        self.xs = [margin + i * (width - 2 * margin) / (n - 1) for i in range(n)]
        self.w = width
        self.y = top + 62
        self.top = top
        self.ops = []
        self.frames = []

    # --- recording
    def call(self, a, b, text, ret=False):
        y = self.y
        self.ops.append(("msg", a, b, text, ret, y))
        self.y += 19

    def ret(self, a, b, text=""):
        self.call(a, b, text, ret=True)

    def self_call(self, a, text):
        y = self.y
        self.ops.append(("self", a, text, y))
        self.y += 27

    def note(self, a, text, w=140):
        self.ops.append(("note", a, text, self.y, w))
        self.y += 22

    def frame(self, kind, guard, a, b):
        self.frames.append([kind, guard, a, b, self.y, None, []])
        self.y += 27

    def els(self, guard):
        fr = [f for f in self.frames if f[5] is None][-1]
        fr[6].append((self.y, guard))
        self.y += 24

    def end(self):
        fr = [f for f in self.frames if f[5] is None][-1]
        fr[5] = self.y
        self.y += 10

    # --- activation bars (execution occurrences)
    def _activations(self):
        """Work out when each participant is busy, from the order of calls and returns.

        A participant becomes active when it receives a call and stops when it returns to its caller.
        Inside an alt frame a later branch starts again at that branch's divider line.
        """
        dividers = sorted([f[4] + 13 for f in self.frames] + [ey for f in self.frames for ey, _ in f[6]])
        open_at, last_end, spans = {}, {}, []

        def start(i, y, reopen):
            if i == 0 or i in open_at:      # the actor itself gets no bar
                return
            y0 = y - 4
            if reopen:
                prev = [d for d in dividers if last_end.get(i, -1) < d < y]
                if prev:
                    y0 = prev[0] + 2
            open_at[i] = y0

        def stop(i, y):
            # a return also ends anything it called that is still open (callees sit to its right)
            for j in sorted(k for k in open_at if k >= i):
                spans.append((j, open_at.pop(j), y + 2))
                last_end[j] = y

        for op in self.ops:
            if op[0] == "msg":
                _, a, b, _t, ret, y = op
                if ret:
                    start(a, y, True)
                    start(b, y, True)
                    stop(a, y)
                else:
                    start(a, y, True)
                    start(b, y, False)
            elif op[0] == "self":
                start(op[1], op[3], True)
        end_y = self.y + 2
        for i, y0 in list(open_at.items()):
            spans.append((i, y0, end_y))
        return spans

    # --- drawing
    def draw(self):
        H = self.y + 12
        D = Dia(self.w, H)
        spans = self._activations()
        BW = 8

        def busy(i, y):
            return any(s[0] == i and s[1] <= y <= s[2] for s in spans)
        for f in self.frames:
            kind, guard, a, b, y0, y1, elses = f
            x0, x1 = self.xs[a] - 38, self.xs[b] + 38
            x0, x1 = max(2, x0), min(self.w - 2, x1)
            D.d.add(Rect(x0, D.Y(y1), x1 - x0, y1 - y0, fillColor=None, strokeColor=GREY, strokeWidth=0.8))
            lw = tw(kind, 8, "Cal-B") + 12
            D.d.add(Polygon([x0, D.Y(y0), x0 + lw, D.Y(y0), x0 + lw, D.Y(y0 + 9), x0 + lw - 5, D.Y(y0 + 13),
                             x0, D.Y(y0 + 13)], fillColor=HEAD, strokeColor=GREY, strokeWidth=0.8))
            D.text(x0 + 5, y0 + 10, kind, 8, "Cal-B", "start", NAVY)
            for ey, eg in elses:
                D.d.add(Line(x0, D.Y(ey), x1, D.Y(ey), strokeColor=GREY, strokeWidth=0.8, strokeDashArray=[4, 3]))
        # lifelines and heads
        for i, (label, actor) in enumerate(self.parts):
            x = self.xs[i]
            top = self.top
            if actor:
                D.d.add(Circle(x, D.Y(top + 7), 5.5, fillColor=colors.white, strokeColor=INK, strokeWidth=1))
                for seg in [((x, top + 12.5), (x, top + 29)), ((x - 10, top + 18), (x + 10, top + 18)),
                            ((x, top + 29), (x - 8, top + 40)), ((x, top + 29), (x + 8, top + 40))]:
                    _line(D, list(seg), width=1)
                D.text(x, top + 51, label, 8.5, "Cal-B", "middle", INK)
                ly = top + 55
            else:
                bw = max(70, tw(label, 8.5, "Cal-B") + 14)
                D.d.add(Rect(x - bw / 2, D.Y(top + 46), bw, 26, fillColor=HEAD, strokeColor=INK, strokeWidth=0.9))
                D.text(x, top + 36, label, 8.5, "Cal-B", "middle", INK)
                ly = top + 46
            D.d.add(Line(x, D.Y(ly), x, D.Y(H - 4), strokeColor=GREY, strokeWidth=0.7, strokeDashArray=[3, 3]))
        for i, y0, y1 in spans:
            x = self.xs[i]
            D.d.add(Rect(x - BW / 2, D.Y(y1), BW, y1 - y0, fillColor=colors.white, strokeColor=INK,
                         strokeWidth=0.8))
        for op in self.ops:
            if op[0] == "self":
                _, a, text, y = op       # nested bar for a call an object makes on itself
                x = self.xs[a] + 3
                D.d.add(Rect(x - BW / 2, D.Y(y + 15), BW, 11, fillColor=HEAD, strokeColor=INK, strokeWidth=0.8))
        for op in self.ops:
            if op[0] == "msg":
                _, a, b, text, ret, y = op
                xa, xb = self.xs[a], self.xs[b]
                d = 1 if xb > xa else -1
                if busy(a, y):
                    xa += d * BW / 2
                if busy(b, y):
                    xb -= d * BW / 2
                _line(D, [(xa, y), (xb - d * 0.5, y)], dash=[4, 2] if ret else None)
                _head(D, (xa, y), (xb, y), "open" if ret else "filled")
                D.text((self.xs[a] + self.xs[b]) / 2, y - 3, text, 7.6, "Cal-I" if ret else "Cal", "middle", INK)
            elif op[0] == "self":
                _, a, text, y = op
                x = self.xs[a] + BW / 2
                _line(D, [(x, y), (x + 20, y), (x + 20, y + 11), (x + 3.5, y + 11)])
                _head(D, (x + 20, y + 11), (x + 3, y + 11), "filled")
                D.text(x + 24, y + 8, text, 7.6, "Cal", "start", INK)
            elif op[0] == "note":
                _, a, text, y, w = op
                x = self.xs[a] + 8
                if x + w > self.w - 2:
                    x = self.xs[a] - w - 8
                D.d.add(Polygon([x, D.Y(y - 4), x + w - 6, D.Y(y - 4), x + w, D.Y(y + 2), x + w, D.Y(y + 14),
                                 x, D.Y(y + 14)], fillColor=colors.HexColor("#FFF9DB"),
                                strokeColor=colors.HexColor("#C9A227"), strokeWidth=0.7))
                D.text(x + 4, y + 8, text, 7.3, "Cal-I", "start", INK)
        # guards last, on a white backing, so activation bars never hide them
        for f in self.frames:
            kind, guard, a, b, y0, y1, elses = f
            x0 = max(2, self.xs[a] - 38)
            lw = tw(kind, 8, "Cal-B") + 12
            for gx, gy, g in [(x0 + lw + 5, y0 + 10, guard)] + [(x0 + 5, ey + 11, eg) for ey, eg in elses]:
                D.d.add(Rect(gx - 1.5, D.Y(gy + 2.5), tw(g, 8, "Cal-I") + 3, 10.5, fillColor=colors.white,
                             strokeColor=None, strokeWidth=0))
                D.text(gx, gy, g, 8, "Cal-I", "start", INK)
        return D.d


# ---- System sequence diagrams (system as a black box)
def ssd_login():
    s = Seq([("User", True), (":USQMS System", False)], width=330)
    s.call(0, 1, "openLoginPage()")
    s.ret(1, 0, "login form")
    s.call(0, 1, "login(email, password)")
    s.frame("alt", "[credentials valid and account active]", 0, 1)
    s.ret(1, 0, "home page for the user's role")
    s.els("[else]")
    s.ret(1, 0, "\"Invalid e-mail or password\"")
    s.end()
    s.call(0, 1, "logout()")
    s.ret(1, 0, "login page")
    return s.draw()


def ssd_join():
    s = Seq([("Student", True), (":USQMS System", False)], width=330)
    s.call(0, 1, "viewServices()")
    s.ret(1, 0, "open services + waiting counts")
    s.call(0, 1, "joinQueue(serviceId)")
    s.frame("alt", "[service open and no active ticket]", 0, 1)
    s.ret(1, 0, "ticket(number, status = Waiting)")
    s.els("[service closed or active ticket exists]")
    s.ret(1, 0, "error message")
    s.end()
    s.frame("loop", "[every 5 s while the page is open]", 0, 1)
    s.call(0, 1, "getTicketStatus()")
    s.ret(1, 0, "status, servingNumber, ticketsAhead")
    s.end()
    s.frame("opt", "[ticket is still Waiting]", 0, 1)
    s.call(0, 1, "cancelTicket(ticketId)")
    s.ret(1, 0, "ticket status = Cancelled")
    s.end()
    return s.draw()


def ssd_staff():
    s = Seq([("Staff", True), (":USQMS System", False)], width=330)
    s.call(0, 1, "openQueue(serviceId)")
    s.ret(1, 0, "Serving ticket, Waiting list")
    s.call(0, 1, "callNext(serviceId)")
    s.frame("alt", "[no ticket Serving and queue not empty]", 0, 1)
    s.ret(1, 0, "now serving ticket N")
    s.els("[a ticket is already Serving]")
    s.ret(1, 0, "\"complete or skip it first\"")
    s.els("[queue is empty]")
    s.ret(1, 0, "\"the queue is empty\"")
    s.end()
    s.frame("alt", "[student present]", 0, 1)
    s.call(0, 1, "completeTicket(serviceId)")
    s.ret(1, 0, "ticket N = Completed")
    s.els("[student absent]")
    s.call(0, 1, "skipTicket(serviceId)")
    s.ret(1, 0, "ticket N = Skipped")
    s.end()
    return s.draw()


def ssd_admin():
    s = Seq([("Admin", True), (":USQMS System", False)], width=330)
    s.call(0, 1, "createService(name, description, isOpen)")
    s.ret(1, 0, "service created / validation error")
    s.call(0, 1, "toggleService(serviceId)")
    s.ret(1, 0, "service open / closed")
    s.call(0, 1, "createStaff(name, email, password, serviceIds)")
    s.frame("alt", "[input valid and e-mail unused]", 0, 1)
    s.ret(1, 0, "staff account with assignments")
    s.els("[else]")
    s.ret(1, 0, "validation error")
    s.end()
    s.call(0, 1, "updateStaff(id, ..., serviceIds, isActive)")
    s.ret(1, 0, "updated account")
    return s.draw()


# ---- Detailed sequence diagrams (inside the system)
def sd_login():
    s = Seq([("User", True), (":Browser", False), (":auth controller", False), (":auth_service", False),
             (":User (model)", False)])
    s.call(0, 1, "enter e-mail, password")
    s.call(1, 2, "POST /login")
    s.self_call(2, "check_csrf()")
    s.call(2, 3, "authenticate(email, pw)")
    s.call(3, 4, "SELECT user WHERE email")
    s.ret(4, 3, "user | None")
    s.call(3, 4, "check_password(pw)")
    s.ret(4, 3, "True | False")
    s.ret(3, 2, "user | None")
    s.frame("alt", "[user returned]", 1, 4)
    s.self_call(2, "session['user_id'] = id")
    s.ret(2, 1, "302 redirect to role home page")
    s.els("[None]")
    s.ret(2, 1, "login.html + \"Invalid e-mail or password\"")
    s.end()
    s.ret(1, 0, "page shown")
    return s.draw()


def sd_join():
    s = Seq([("Student", True), (":Browser", False), (":student controller", False),
             (":queue_service", False), (":Ticket / DB", False)])
    s.call(0, 1, "click Join queue")
    s.call(1, 2, "POST /student/join/{id}")
    s.self_call(2, "@role_required(STUDENT)")
    s.call(2, 3, "join_queue(student, id)")
    s.call(3, 4, "get Service(id), active ticket?")
    s.ret(4, 3, "service, active")
    s.frame("alt", "[service closed or active ticket exists]", 1, 4)
    s.ret(3, 2, "raise QueueError(message)")
    s.ret(2, 1, "redirect /student/services + warning")
    s.els("[else]")
    s.call(3, 4, "SELECT MAX(daily_number) today")
    s.ret(4, 3, "n")
    s.call(3, 4, "INSERT Ticket(n+1, Waiting); COMMIT")
    s.note(4, "UNIQUE constraint violated? retry", 128)
    s.ret(3, 2, "ticket")
    s.ret(2, 1, "redirect /student/ticket + success")
    s.end()
    s.call(1, 2, "GET /student/ticket")
    s.call(2, 3, "ticket_status(ticket)")
    s.ret(3, 2, "number, status, serving, ahead")
    s.ret(2, 1, "render student/ticket.html")
    s.ret(1, 0, "ticket shown")
    return s.draw()


def sd_call_next():
    s = Seq([("Staff", True), (":Browser", False), (":staff controller", False),
             (":queue_service", False), (":Ticket / DB", False)])
    s.call(0, 1, "click Call next")
    s.call(1, 2, "POST /staff/queue/{id}/next")
    s.self_call(2, "@role_required(STAFF)")
    s.call(2, 3, "call_next(staff, id)")
    s.self_call(3, "require_assignment(staff, id)")
    s.frame("alt", "[not assigned]", 1, 4)
    s.ret(3, 2, "raise AccessDenied")
    s.ret(2, 1, "403 Access denied page")
    s.els("[assigned]")
    s.call(3, 4, "serving_ticket(id)")
    s.ret(4, 3, "ticket | None")
    s.call(3, 4, "waiting_tickets(id)")
    s.ret(4, 3, "list ordered by created_at")
    s.frame("alt", "[Serving exists or list empty]", 2, 4)
    s.ret(3, 2, "raise QueueError")
    s.els("[else]")
    s.call(3, 4, "UPDATE status=Serving WHERE Waiting")
    s.ret(4, 3, "1 row; COMMIT")
    s.ret(3, 2, "ticket")
    s.end()
    s.ret(2, 1, "redirect queue page + message")
    s.end()
    s.ret(1, 0, "queue page refreshed")
    return s.draw()


# =============================================================================== communication diagram
def communication():
    """Communication diagram for UC-05 Call next (same interaction as Figure SD-2)."""
    D = Dia(W, 245)

    def obj(x, y, w, label):
        D.d.add(Rect(x - w / 2, D.Y(y + 13), w, 26, fillColor=HEAD, strokeColor=INK, strokeWidth=0.9))
        D.text(x, y + 3, label, 8.5, "Cal-B", "middle", INK)
        lw = tw(label, 8.5, "Cal-B")
        D.d.add(Line(x - lw / 2, D.Y(y + 5), x + lw / 2, D.Y(y + 5), strokeColor=INK, strokeWidth=0.6))

    # actor
    ax, ay = 34, 92
    D.d.add(Circle(ax, D.Y(ay - 18), 5.5, fillColor=colors.white, strokeColor=INK))
    for seg in [((ax, ay - 12.5), (ax, ay + 3)), ((ax - 9, ay - 7), (ax + 9, ay - 7)),
                ((ax, ay + 3), (ax - 7, ay + 14)), ((ax, ay + 3), (ax + 7, ay + 14))]:
        _line(D, list(seg), width=1)
    D.text(ax, ay + 25, "mona : User", 8.5, "Cal-B", "middle", INK)
    obj(190, 90, 120, ":staff controller")
    obj(400, 90, 110, ":queue_service")
    obj(400, 215, 110, "t3 : Ticket")
    _line(D, [(52, 90), (130, 90)])
    _line(D, [(250, 90), (345, 90)])
    _line(D, [(400, 103), (400, 202)])
    # self link on queue_service
    _line(D, [(385, 77), (385, 56), (415, 56), (415, 77)])
    _head(D, (415, 60), (415, 77), "filled")
    D.text(400, 49, "1.1.1: require_assignment(mona, sid)", 7.8, "Cal", "middle", INK)
    # messages
    D.text(92, 78, "1: POST /next", 7.8, "Cal", "middle", INK)
    arrow(D, [(70, 83), (114, 83)])
    D.text(130, 115, "1.2: redirect + \"Now serving 003\"", 7.8, "Cal", "middle", INK)
    arrow(D, [(114, 100), (70, 100)])
    D.text(298, 78, "1.1: call_next(mona, sid)", 7.8, "Cal", "middle", INK)
    arrow(D, [(266, 83), (330, 83)])
    for i, t in enumerate(["1.1.2: serving_ticket(sid)  ->  None",
                           "1.1.3: waiting_tickets(sid)  ->  [t3, t4, t5]",
                           "1.1.4: status := Serving  (conditional UPDATE, COMMIT)"]):
        D.text(392, 128 + i * 13, t, 7.8, "Cal", "end", INK)
    arrow(D, [(396, 120), (396, 170)])
    return D.d


# =============================================================================== object diagram
def object_diagram():
    D = Dia(W, 260)

    def obj(x, y, w, title, slots):
        h = 18 + len(slots) * 10.5 + 5
        D.d.add(Rect(x, D.Y(y + h), w, h, fillColor=colors.white, strokeColor=INK, strokeWidth=0.9))
        D.d.add(Rect(x, D.Y(y + 18), w, 18, fillColor=HEAD, strokeColor=INK, strokeWidth=0.9))
        D.text(x + w / 2, y + 12.5, title, 8.3, "Cal-B", "middle", INK)
        tww = tw(title, 8.3, "Cal-B")
        D.d.add(Line(x + w / 2 - tww / 2, D.Y(y + 14.5), x + w / 2 + tww / 2, D.Y(y + 14.5), strokeColor=INK,
                     strokeWidth=0.6))
        for i, sl in enumerate(slots):
            D.text(x + 5, y + 27 + i * 10.5, sl, 7.5, "Cal", "start", INK)
        return (x, y, x + w, y + h)

    mona = obj(10, 10, 140, "mona : User", ["role = \"Staff\"", "is_active = true"])
    aff = obj(185, 10, 140, "affairs : Service", ["service_name = \"Student Affairs\"", "is_open = true"])
    reg = obj(360, 10, 140, "registration : Service", ["service_name = \"Registration\"", "is_open = true"])
    t2 = obj(110, 130, 130, "t2 : Ticket", ["daily_number = 2", "status = Serving", "queue_date = today"])
    t3 = obj(270, 130, 130, "t3 : Ticket", ["daily_number = 3", "status = Waiting", "queue_date = today"])
    sara = obj(10, 210, 120, "sara : User", ["role = \"Student\""])
    omar = obj(380, 210, 120, "omar : User", ["role = \"Student\""])
    _line(D, [(150, 30), (185, 30)]); D.text(167, 26, "assigned", 7, "Cal-I", "middle", GREY)
    _line(D, [(80, 52), (80, 70), (430, 70), (430, 52)]); D.text(330, 67, "assigned", 7, "Cal-I", "middle", GREY)
    _line(D, [(225, 52), (190, 130)])
    _line(D, [(285, 52), (320, 130)])
    D.text(255, 100, "queue", 7, "Cal-I", "middle", GREY)
    _line(D, [(70, 210), (70, 160), (110, 160)]); D.text(74, 190, "owns", 7, "Cal-I", "start", GREY)
    _line(D, [(440, 210), (440, 160), (400, 160)]); D.text(436, 190, "owns", 7, "Cal-I", "end", GREY)
    return D.d
