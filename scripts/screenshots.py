"""Render every page with demo data and screenshot it with headless Chrome.

Usage:  python scripts/screenshots.py     (writes docs/screenshots/*.png)
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app import create_app                      # noqa: E402
from app.extensions import db                    # noqa: E402
from app.models import Service, User             # noqa: E402
from app.seed import DEMO_PASSWORD, seed_demo_data  # noqa: E402
from app.services import queue_service           # noqa: E402
from config import TestConfig                    # noqa: E402

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT = os.path.join(ROOT, "docs", "screenshots")
HTML = os.path.join(ROOT, "screenshots_html")
STATIC = "file:///" + os.path.join(ROOT, "app", "static").replace("\\", "/") + "/"


def shot(name, html, width=1280, height=820):
    html = html.replace('href="/static/', f'href="{STATIC}').replace('src="/static/', f'src="{STATIC}')
    html = html.replace('<script src="' + STATIC + 'js/live.js"></script>', "")   # no polling
    path = os.path.join(HTML, name + ".html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    png = os.path.join(OUT, name + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={width},{height}", "--virtual-time-budget=4000",
                    f"--screenshot={png}", "file:///" + path.replace("\\", "/")],
                   check=True, capture_output=True)
    print("saved", png)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(HTML, exist_ok=True)
    app = create_app(TestConfig)
    with app.app_context():
        seed_demo_data()
        user = {u.email.split("@")[0].split(".")[0]: u for u in User.query.all()}
        svc = {s.service_name: s for s in Service.query.all()}
        aff = svc["Student Affairs"].service_id
        # build a realistic queue: 1 completed, 1 serving, 3 waiting
        for who in ("ahmed", "sara", "omar", "nour", "yassin"):
            queue_service.join_queue(user[who], aff)
        queue_service.call_next(user["mona"], aff)
        queue_service.finish_ticket(user["mona"], aff, "Completed")
        queue_service.call_next(user["mona"], aff)

        c = app.test_client()

        def as_(email):
            c.post("/logout")
            c.post("/login", data={"email": email, "password": DEMO_PASSWORD})
            c.get("/", follow_redirects=True)  # consume the "Welcome" message

        def get(url):
            return c.get(url).get_data(as_text=True)

        c.post("/logout")
        get("/login")                      # consume the "logged out" message
        shot("01_login", get("/login"))
        shot("02_login_error", c.post("/login", data={"email": "student@usqms.edu",
                                                      "password": "wrong"}).get_data(as_text=True))

        as_("yassin@student.usqms.edu")
        shot("03_student_services", get("/student/services"))
        shot("04_student_ticket_waiting", get("/student/ticket"))
        shot("04m_student_ticket_mobile", get("/student/ticket"), 500, 900)

        as_("sara@student.usqms.edu")
        shot("05_student_ticket_your_turn", get("/student/ticket"))

        as_("mona.staff@usqms.edu")
        shot("06_staff_dashboard", get("/staff/"))
        shot("07_staff_queue", get(f"/staff/queue/{aff}"))
        shot("07m_staff_queue_mobile", get(f"/staff/queue/{aff}"), 500, 900)

        as_("admin@usqms.edu")
        shot("08_admin_dashboard", get("/admin/"))
        shot("09_admin_services", get("/admin/services"))
        shot("10_admin_service_form", get(f"/admin/services/{aff}/edit"))
        shot("11_admin_staff", get("/admin/staff"))
        shot("12_admin_staff_form", get(f"/admin/staff/{user['mona'].user_id}/edit"))

        as_("yassin@student.usqms.edu")
        shot("13_access_denied", c.get("/admin/").get_data(as_text=True))


if __name__ == "__main__":
    main()
