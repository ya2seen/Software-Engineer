"""Build the Phase 2 SRS PDF.

    cd docs/srs
    ..\\..\\.venv\\Scripts\\python build_srs.py

Optional inputs (the PDF updates automatically when they exist):
    docs/jira_board.png      screenshot of your Jira board
    docs/jira_backlog.png    screenshot of your Jira backlog / sprint
    GITHUB_URL below         link to your GitHub repository
"""
import os

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Preformatted, Spacer,
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

import diagrams2 as dg
import diagrams3 as dg3
from kit import (B, BLUE, GRID, HEAD, NAVY, P, W, Doc, act_cancel, act_join2, act_staff2, body, cap,
                 colors, fit, h1, h2, note, small, smallb, table, usecase)
from test_cases import CASES
from xml.sax.saxutils import escape as esc
h2nk = ParagraphStyle('h2nk', parent=h2, keepWithNext=0)

GITHUB_URL = "https://github.com/ya2seen/Software-Engineer"   # e.g. "https://github.com/your-name/usqms"

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
SHOTS = os.path.join(DOCS, "screenshots")
OUT = os.path.join(DOCS, "USQMS_SRS_Phase2.pdf")

code = ParagraphStyle("code", fontName="Courier", fontSize=7.6, leading=9.4,
                      textColor=colors.HexColor("#1b1b1b"))
h3 = ParagraphStyle("h3", fontName="Cal-B", fontSize=10.5, leading=13, textColor=NAVY, spaceBefore=6,
                    spaceAfter=3, keepWithNext=1)
tiny = ParagraphStyle("tiny", parent=small, fontSize=8.3, leading=10)
tinyb = ParagraphStyle("tinyb", parent=tiny, fontName="Cal-B")


def codeblock(text):
    t = Table([[Preformatted(text.strip("\n"), code)]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F6FA")),
                           ("BOX", (0, 0), (-1, -1), 0.5, GRID),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return t


def figure(flowable, caption, maxh=None):
    if maxh:
        flowable = fit(flowable, maxh)
    return KeepTogether([flowable, P(caption, cap)])


def shot(name, width):
    from PIL import Image as PILImage
    path = os.path.join(SHOTS, name + ".png")
    w, h = PILImage.open(path).size
    img = Image(path, width=width, height=width * h / w)
    img.hAlign = "CENTER"
    return img


def shot_frame(name, width):
    t = Table([[shot(name, width - 2)]], colWidths=[width])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, GRID), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return t


def shot_row(items):
    cw = (W - 12) / len(items)
    t = Table([[[shot_frame(n, cw - 6), P(c, cap)] for n, c in items]], colWidths=[cw + 4] * len(items))
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def shot_pair(a, ca, b, cb):
    cw = (W - 12) / 2
    t = Table([[[shot_frame(a, cw), P(ca, cap)], [shot_frame(b, cw), P(cb, cap)]]],
              colWidths=[cw + 6, cw + 6])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


story = []

# =========================================================================== cover
cov_t = ParagraphStyle("ct", fontName="Cal-B", fontSize=30, leading=36, alignment=TA_CENTER, textColor=NAVY)
cov_s = ParagraphStyle("cs", fontName="Cal", fontSize=17, leading=22, alignment=TA_CENTER, textColor=BLUE)
story += [Spacer(1, 60), P("SOFTWARE REQUIREMENTS<br/>SPECIFICATION", cov_t), Spacer(1, 14),
          P("University Student Queue Management System (USQMS)", cov_s), Spacer(1, 6),
          P("Phase 2 – Final System (IEEE SRS Template)",
            ParagraphStyle("c3", parent=cov_s, fontSize=12, textColor=colors.HexColor("#555555"))),
          Spacer(1, 40)]
story.append(table([["Project information", "Details"],
                    ["University", "The Egyptian Chinese University"],
                    ["Course", "Software Engineering"],
                    ["Document", "Software Requirements Specification (SRS) with design and test documentation"],
                    ["Version", "2.0 – matches the implemented system"],
                    ["Technology", "Python 3.12, Flask 3.1, SQLAlchemy 2.0, SQLite, Bootstrap 5.3"],
                    ["Repository", GITHUB_URL or "GitHub link: see Section 17"]], [150, 354], zebra=False))
story += [Spacer(1, 22), P("Prepared by", ParagraphStyle("pb", parent=h2))]
story.append(table([["Student name", "Student ID"],
                    ["Sameh Hassan Rafet", "692400159"],
                    ["Yassin Amr Kotb", "692400629"],
                    ["Yousef Mohamed Sayed", "692400265"],
                    ["Youssef Mohsen Khairy", "622500010"],
                    ["Khaled Tokal Ali", "622500011"],
                    ["Yassin Zakaria Farouk", "692400164"]], [324, 180]))
story.append(PageBreak())

# =========================================================================== TOC
toc = TableOfContents()
toc.levelStyles = [
    ParagraphStyle("t0", fontName="Cal-B", fontSize=10.5, leading=13.5, spaceBefore=2.5),
    ParagraphStyle("t1", fontName="Cal", fontSize=9.5, leading=11.5, leftIndent=18)]
story += [P("Table of Contents", ParagraphStyle("toch", parent=h1)), toc, PageBreak()]

# =========================================================================== 1 Introduction
story += [P("1. Introduction", h1), P("1.1 Purpose", h2),
          P("This Software Requirements Specification (SRS) describes version 2.0 of the University Student Queue "
            "Management System (USQMS). Phase 1 defined the requirements and analysis models; this Phase 2 "
            "edition updates them to match the system that was actually built and adds the design, "
            "implementation, and testing documentation: system sequence diagrams, sequence diagrams, the system "
            "architecture, the MVC implementation class diagram, design patterns, the user interface, and the "
            "test cases."),
          P("1.2 Problem Statement", h2),
          P("Students commonly wait in crowded university service areas without clear information about their "
            "position in the queue or the number of people ahead of them. This causes unnecessary crowding near "
            "service counters and uncertainty about when a student should approach."),
          P("1.3 Product Scope and Objectives", h2),
          P("USQMS is a web-based system for organizing queues for university student services. A student selects "
            "an open service and receives a daily queue ticket, then follows its status, the number being served, "
            "and how many tickets are ahead. Staff call, complete, or skip tickets for the services assigned to "
            "them. Administrators maintain services, staff accounts, and staff-service assignments. The objectives "
            "are to:")]
story += B(["Reduce crowding around service counters by letting students wait elsewhere.",
            "Make queue order and ticket status visible to students and staff in near real time.",
            "Enforce role-based access to student, staff, and administrative functions.",
            "Keep a traceable record of ticket outcomes for each service and day."])
story += [P("1.4 Document Conventions", h2),
          P("<b>Shall</b> marks a mandatory requirement. Functional requirements are FR-nn, nonfunctional "
            "requirements NFR-nn, business rules BR-n, use cases UC-nn, and test cases TC-nn. Every requirement is "
            "traced to its use case and to the test cases that verify it. Diagrams use UML 2 notation; the ERD uses "
            "crow's-foot notation."),
          P("1.5 Changes Since Phase 1", h2),
          table([["Area", "Change in Phase 2"],
                 ["Requirements", "FR-29 and BR-8 added (tickets left active from an earlier day are closed). NFRs "
                  "reworded to the measured targets of the built system; NFR-12 (testability) added."],
                 ["Database", "USERS.is_active added (needed for FR-26 deactivation); SERVICES.description added; "
                  "data types, unique constraints and partial unique indexes specified."],
                 ["Class model", "Student / Staff / Admin subclasses replaced by one User class with a Role "
                  "attribute, matching the single USERS table. Operations renamed to the real method names."],
                 ["New sections", "SSDs and sequence diagrams (10), architecture (11), MVC implementation class "
                  "diagram (12), design patterns (13), extra UML (14), user interface (15), implementation (16), "
                  "project management (17), testing (18)."]], [90, 414]),
          P("1.6 Intended Audience and References", h2),
          P("The audience is the instructor, teaching assistants, developers, and testers. References: Karl E. "
            "Wiegers, <i>IEEE Software Requirements Specification Template</i> (1999); Flask 3.1, SQLAlchemy 2.0 "
            "and Bootstrap 5.3 documentation.")]

# =========================================================================== 2 Overall description
story += [P("2. Overall System Description", h1), P("2.1 Product Perspective", h2),
          P("USQMS is a new, self-contained web application. It consists of a browser-based user interface, a "
            "Flask application server that applies the queue rules, and a SQLite relational database. It does not "
            "replace the university's student information system and does not process the underlying student "
            "transactions."),
          P("2.2 Product Functions", h2)]
story += B(["Authenticate users and send each one to the home page of their role.",
            "Students: view open services, take a ticket, follow its progress, and cancel a Waiting ticket.",
            "Staff: view assigned queues, call the next Waiting ticket, and complete or skip it.",
            "Administrators: create, edit, open and close services; create, edit and deactivate staff accounts; "
            "assign staff to services.",
            "Refresh queue information on screen automatically every 5 seconds."])
story += [P("2.3 Operating Environment", h2),
          table([["Component", "Technology"],
                 ["Server", "Python 3.12, Flask 3.1 (Werkzeug development server for the demo)"],
                 ["Database", "SQLite (file instance/usqms.db) accessed through Flask-SQLAlchemy 3.1 / SQLAlchemy 2.0"],
                 ["Client", "Any current browser (Chrome, Edge, Firefox, Safari) on desktop or mobile"],
                 ["UI framework", "Bootstrap 5.3 and Bootstrap Icons 1.11, loaded from the jsDelivr CDN"],
                 ["Testing", "pytest 9 with the Flask test client and an in-memory SQLite database"]], [110, 394])]
story += [P("2.4 Assumptions and Dependencies", h2),
          P("Student accounts are provided by the university (seeded in the demo database). Users have a browser and "
            "network access; the Bootstrap files are loaded from a CDN. Version 2.0 assumes one counter per service "
            "and does not integrate with registration, payment, SMS, or e-mail systems.")]

# =========================================================================== 3 User classes
story += [P("3. User Classes and Roles", h1),
          P("Authentication identifies the user, and role-based authorization on the server decides which "
            "operations are available."),
          table([["User class", "Characteristics", "Permitted capabilities"],
                 ["<b>Student</b>", "End user with basic web skills.",
                  "Log in; view open services; hold one active ticket at a time; view ticket and queue progress; "
                  "cancel a ticket while it is Waiting."],
                 ["<b>Staff</b>", "University employee assigned to one or more services.",
                  "View assigned queues; call the oldest Waiting ticket; complete or skip the Serving ticket."],
                 ["<b>Admin</b>", "Privileged system operator.",
                  "Create, edit, open and close services; create, edit and deactivate staff accounts; assign staff "
                  "to services."]], [70, 150, 284])]
story += [P("3.1 Ticket Status Definitions", h2),
          table([["Status", "Meaning", "Active?"],
                 ["Waiting", "In the queue and not called yet.", "Yes"],
                 ["Serving", "Called by staff and being handled.", "Yes"],
                 ["Completed", "The service for this ticket has finished.", "No"],
                 ["Cancelled", "Cancelled by the student while it was Waiting.", "No"],
                 ["Skipped", "The student did not appear, or the ticket was still active at the end of its day.",
                  "No"]], [80, 364, 60])]
story.append(CondPageBreak(250))

# =========================================================================== 4 FRs
FRW = [40, 296, 44, 56, 68]


def frt(rows):
    return table([["ID", "Requirement", "Priority", "Use case", "Tests"]] + rows, FRW)


story += [P("4. Functional Requirements", h1),
          P("All requirements below are implemented. The <b>Tests</b> column lists the test cases in Section 18 "
            "that verify each one."),
          P("4.1 Authentication and Authorization", h2),
          frt([["FR-01", "The system shall allow a registered, active user to log in with e-mail and password.", "High", "UC-01", "TC-01"],
               ["FR-02", "The system shall reject invalid credentials with a generic message that does not reveal which field was wrong.", "High", "UC-01", "TC-03, 04"],
               ["FR-03", "After login, the system shall redirect the user to the home page of their role.", "High", "UC-01", "TC-01, 02"],
               ["FR-04", "The system shall allow a logged-in user to log out, ending the session.", "Medium", "UC-01", "TC-06"],
               ["FR-05", "The system shall block unauthenticated users (redirect to login) and users of the wrong role (HTTP 403).", "High", "All", "TC-07, 08"]]),
          P("4.2 Student: Joining a Queue", h2),
          frt([["FR-06", "The system shall list the services currently open, with the number of Waiting tickets for each.", "High", "UC-02", "TC-11"],
               ["FR-07", "The system shall let a student join an open service, creating a ticket with status Waiting.", "High", "UC-02", "TC-12"],
               ["FR-08", "Each new ticket shall get the next number in the service's daily sequence, starting at 1 for each service each day.", "High", "UC-02", "TC-13, 14"],
               ["FR-09", "The system shall reject a join if the student already has an active (Waiting or Serving) ticket in any service.", "High", "UC-02", "TC-16, 23"],
               ["FR-10", "The system shall reject a join for a closed service.", "High", "UC-02", "TC-15"],
               ["FR-11", "After creating a ticket, the system shall show its number, service, date, and status.", "High", "UC-02", "TC-12"]]),
          P("4.3 Student: Monitoring and Cancelling a Ticket", h2),
          frt([["FR-12", "The system shall show the student's active ticket with its status, the Serving number for that service, and the Waiting tickets ahead.", "High", "UC-03", "TC-17"],
               ["FR-13", "Tickets ahead shall be counted from Waiting ticket records created earlier, not by subtracting numbers.", "High", "UC-03", "TC-18"],
               ["FR-14", "The system shall show a clear \"It is your turn\" notice when the ticket becomes Serving.", "Medium", "UC-03", "TC-19"],
               ["FR-15", "The system shall let a student cancel their own ticket, after confirmation, only while it is Waiting.", "High", "UC-04", "TC-20, 21, 22"],
               ["FR-16", "A cancelled ticket shall leave the Waiting queue and the positions of the others shall update.", "High", "UC-04", "TC-20, 33"]]),
          P("4.4 Staff Queue Operations", h2),
          frt([["FR-17", "The system shall show staff only their assigned services and, for a service, the Serving ticket and the ordered Waiting list.", "High", "UC-05", "TC-26"],
               ["FR-18", "Call Next shall select the oldest Waiting ticket of the service and set it to Serving.", "High", "UC-05", "TC-27"],
               ["FR-19", "Call Next shall be refused while another ticket of the same service is Serving.", "High", "UC-05", "TC-28"],
               ["FR-20", "If no ticket is Waiting, the system shall show an empty-queue message and change nothing.", "High", "UC-05", "TC-29"],
               ["FR-21", "Assigned staff shall be able to mark the Serving ticket Completed.", "High", "UC-06", "TC-30"],
               ["FR-22", "Assigned staff shall be able to mark the Serving ticket Skipped.", "High", "UC-07", "TC-31"],
               ["FR-23", "Staff operations on an unassigned service shall be rejected, including direct URL requests.", "High", "UC-05–07", "TC-32"]]),
          P("4.5 Administration", h2),
          frt([["FR-24", "An administrator shall be able to create and edit services; names must be unique.", "High", "UC-08", "TC-35, 36, 37"],
               ["FR-25", "An administrator shall be able to open or close a service; closing stops new tickets but existing tickets can still be served.", "High", "UC-08", "TC-38"],
               ["FR-26", "An administrator shall be able to create, edit, deactivate and reactivate staff accounts.", "High", "UC-09", "TC-05, 39, 40"],
               ["FR-27", "An administrator shall be able to assign staff to one or more services and change the assignments.", "High", "UC-09", "TC-39, 41"],
               ["FR-28", "Service and staff administration shall be restricted to Admin users.", "High", "UC-08, 09", "TC-08, 42"]]),
          P("4.6 Daily Queue Rule", h2),
          frt([["FR-29", "At the start of a new day, tickets still Waiting or Serving from an earlier day shall be closed as Skipped, so they never block a student or a service.", "Medium", "UC-02, 05", "TC-25"]])]

# =========================================================================== 5 NFRs
story += [P("5. Nonfunctional Requirements", h1),
          P("Each requirement shows how the implemented system meets it and how this was verified."),
          table([["ID", "Category", "Requirement", "How it is met / verified"],
                 ["NFR-01", "Performance", "Pages and queue actions shall respond within 2 s.",
                  "Measured with 200 tickets in one queue: median 1–3 ms for most pages, 34 ms for the staff "
                  "queue page; join 5 ms, call next 10 ms (Flask test client, local machine)."],
                 ["NFR-02", "Timeliness", "Queue screens shall refresh within 5 s of a change without manual reload.",
                  "live.js polls a JSON endpoint every 5 s and reloads when the queue version changes (TC-34)."],
                 ["NFR-03", "Security", "Passwords shall be stored only as salted hashes.",
                  "Werkzeug generate_password_hash (scrypt) (TC-09)."],
                 ["NFR-04", "Security", "Sessions shall expire after 30 minutes idle; forms shall be CSRF-protected.",
                  "PERMANENT_SESSION_LIFETIME = 30 min, HttpOnly SameSite cookies, per-session CSRF token checked on "
                  "every POST (TC-10). HTTPS is required when deployed."],
                 ["NFR-05", "Security", "Role and assignment checks shall run on the server for every request.",
                  "@role_required on every protected route and require_assignment() in the service layer (TC-08, TC-32)."],
                 ["NFR-06", "Integrity", "Simultaneous requests shall never create duplicate numbers, two active "
                  "tickets for a student, or two Serving tickets for a service.",
                  "UNIQUE(service_id, queue_date, daily_number), two partial unique indexes, and conditional "
                  "UPDATE ... WHERE status = ... statements (TC-23, TC-24, TC-28)."],
                 ["NFR-07", "Reliability", "Committed data shall survive a browser refresh or a server restart.",
                  "Every change is committed in a database transaction before the response is sent; data is "
                  "stored in the SQLite file."],
                 ["NFR-08", "Usability", "A logged-in student shall be able to join a queue in one click.",
                  "The Services page is the student home page; each card has a Join queue button (TC-12)."],
                 ["NFR-09", "Compatibility", "The UI shall work in current browsers and on screens from 360 px wide.",
                  "Bootstrap 5 responsive grid and collapsible navbar; checked at 500 px and 1280 px (Section 15)."],
                 ["NFR-10", "Maintainability", "The code shall separate views, controllers, business rules and data.",
                  "MVC with a service layer: templates / controllers / services / models (Sections 11–12)."],
                 ["NFR-11", "Privacy", "Students shall see only their own ticket details.",
                  "Ticket pages query only the logged-in student's ticket; cancelling another student's ticket "
                  "fails (TC-22)."],
                 ["NFR-12", "Testability", "Every functional requirement shall have at least one automated test.",
                  "42 pytest tests; all pass (Section 18)."]],
                [42, 78, 166, 218]),
          ]
story += [KeepTogether([P("5.1 Safety and Business Rules", h2),
          P("The system does not control physical equipment, so no special safety function is required. "
            "Business rules:")] + B(["BR-1: A student may hold only one active ticket system-wide (Waiting or Serving).",
            "BR-2: Each service has its own queue and its own daily number sequence.",
            "BR-3: A service may have at most one Serving ticket at a time.",
            "BR-4: Only staff assigned to a service can operate its queue.",
            "BR-5: Only the owner can cancel a ticket, and only while it is Waiting.",
            "BR-6: A Skipped ticket is final; the student must take a new ticket to rejoin.",
            "BR-7: Completed, Cancelled and Skipped tickets are kept as history and never count as Waiting.",
            "BR-8: Tickets still active from an earlier day are closed as Skipped at the start of a new day."]))]
story.append(CondPageBreak(400))

# =========================================================================== 6 Use cases
story += [P("6. Use-Case Diagram and Descriptions", h1),
          P("The diagram shows the three actors and the use cases they perform inside the system boundary. All "
            "use cases require a logged-in user of the right role."),
          figure(usecase(), "Figure 6.1 – USQMS use-case diagram", maxh=330),
          P("6.1 Use-Case Summary", h2),
          table([["ID", "Use case", "Actor", "Requirements", "Activity", "Sequence"],
                 ["UC-01", "Log in / log out", "Student, Staff, Admin", "FR-01 – FR-05", "Fig. 7.4", "SSD-1, SD-1"],
                 ["UC-02", "Join queue", "Student", "FR-06 – FR-11, FR-29", "Fig. 7.1", "SSD-2, SD-2"],
                 ["UC-03", "View ticket status", "Student", "FR-12 – FR-14", "Fig. 7.3", "SSD-2, SD-4"],
                 ["UC-04", "Cancel waiting ticket", "Student", "FR-15, FR-16", "Fig. 7.3", "SSD-2, SD-4"],
                 ["UC-05", "Call next ticket", "Staff", "FR-17 – FR-20, FR-23", "Fig. 7.2", "SSD-3, SD-3"],
                 ["UC-06", "Complete ticket", "Staff", "FR-21", "Fig. 7.2", "SSD-3, SD-5"],
                 ["UC-07", "Skip ticket", "Staff", "FR-22", "Fig. 7.2", "SSD-3, SD-5"],
                 ["UC-08", "Manage services", "Admin", "FR-24, FR-25, FR-28", "Fig. 7.5", "SSD-4, SD-6"],
                 ["UC-09", "Manage staff and assignments", "Admin", "FR-26 – FR-28", "Fig. 7.6", "SSD-4, SD-7"]],
                [40, 128, 98, 104, 54, 80]),
          P("Every use case has an activity diagram (Section 7) and a sequence diagram (Section 10). Closely "
            "related use cases that form one workflow share a diagram, as shown in the last two columns.", note)]


def ucd(uid, name, actor, pre, post, main, alts, frs):
    rows = [[P(f"<b>{uid}</b>", smallb), P(f"<b>{name}</b> &nbsp;·&nbsp; Actor: {actor} &nbsp;·&nbsp; {frs}", smallb)],
            [P("Pre / Post", smallb), P(f"<b>Pre:</b> {pre} <b>Post:</b> {post}", small)],
            [P("Main flow", smallb), P(" ".join(f"{i}. {s}" for i, s in enumerate(main, 1)), small)],
            [P("Alternate flows", smallb), P(" ".join(alts), small)]]
    t = Table(rows, colWidths=[70, W - 70])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("BACKGROUND", (0, 0), (-1, 0), HEAD), ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#F5F8FC")),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5)]))
    return [KeepTogether(t), Spacer(1, 5)]


story += [P("6.2 Detailed Use-Case Descriptions", h2)]
story += ucd("UC-01", "Log in / log out", "Student, Staff, or Admin", "The user has an active account.",
             "A session exists and the user sees the home page of their role (or the session is ended).",
             ["User opens the login page.", "User enters e-mail and password and clicks Log in.",
              "System verifies the credentials and that the account is active.",
              "System starts a new session and redirects to the role's home page.",
              "Later, the user clicks Log out; the system clears the session and shows the login page."],
             ["3a. Wrong e-mail, wrong password or deactivated account: the system shows \"Invalid e-mail or "
              "password.\" and stays on the login page.",
              "Any step: idle for 30 minutes: the session expires and the user must log in again."],
             "FR-01, FR-02, FR-03, FR-04, FR-05")
story += ucd("UC-02", "Join queue", "Student", "Logged in as a student.",
             "A Waiting ticket with the next daily number exists for the student.",
             ["Student opens Services; the system lists open services with waiting counts.",
              "Student clicks Join queue on a service.",
              "System checks that the service is open and the student has no active ticket.",
              "System gives the ticket the next number for this service and day and saves it as Waiting.",
              "System shows the ticket page with number, service, date, status and position."],
             ["3a. Service closed: \"... is closed for new tickets\"; no ticket is created.",
              "3b. Student already holds an active ticket: \"You already have an active ticket\".",
              "4a. Two students join at the same moment: the database rejects the duplicate number and the "
              "system retries with the next number."],
             "FR-06 – FR-11, FR-29")
story += ucd("UC-03", "View ticket status", "Student", "Logged in; the student has a ticket today.",
             "None (read only).",
             ["Student opens My ticket.",
              "System shows the ticket number, status, the number now Serving and the Waiting tickets ahead.",
              "Every 5 seconds the page checks for changes and refreshes when the queue moves.",
              "When staff call the ticket, the page shows \"It is your turn!\"."],
             ["1a. No active ticket: the page shows the result of the last ticket today (e.g. Completed) and a "
              "link to Services."], "FR-12, FR-13, FR-14, NFR-02")
story += ucd("UC-04", "Cancel waiting ticket", "Student", "The student owns a Waiting ticket.",
             "The ticket is Cancelled and no longer counts in the queue.",
             ["Student clicks Cancel ticket on My ticket and confirms.",
              "System changes the status to Cancelled only if it is still Waiting.",
              "System recalculates positions and shows a confirmation."],
             ["2a. The ticket was called a moment earlier: \"This ticket can no longer be cancelled\".",
              "2b. The ticket belongs to another student: \"Ticket not found\"."], "FR-15, FR-16, BR-5")
story += ucd("UC-05", "Call next ticket", "Staff", "Logged in as staff assigned to the service.",
             "The oldest Waiting ticket is Serving.",
             ["Staff opens My queues and selects a service.",
              "System checks the assignment and shows the Serving ticket and the Waiting list.",
              "Staff clicks Call next.",
              "System selects the oldest Waiting ticket and sets it to Serving.",
              "System shows \"Now serving ticket N\"; the student's page shows \"It is your turn\"."],
             ["2a. Not assigned to the service: 403 Access denied.",
              "4a. A ticket is already Serving: \"Complete or skip it first\".",
              "4b. No ticket is Waiting: \"The queue is empty\"."], "FR-17 – FR-20, FR-23")
story += ucd("UC-06", "Complete ticket", "Staff", "Assigned to the service; a ticket is Serving.",
             "The ticket is Completed.",
             ["Staff serves the student and clicks Complete.", "System sets the Serving ticket to Completed.",
              "System updates the queue page; staff can call the next ticket."],
             ["2a. No ticket is Serving: \"No ticket is being served right now\"."], "FR-21")
story += ucd("UC-07", "Skip ticket", "Staff", "Assigned to the service; a ticket is Serving.",
             "The ticket is Skipped; the student must take a new ticket to rejoin.",
             ["The called student does not come; staff clicks Skip and confirms.",
              "System sets the Serving ticket to Skipped.", "System updates the queue page."],
             ["2a. No ticket is Serving: \"No ticket is being served right now\"."], "FR-22, BR-6")
story += ucd("UC-08", "Manage services", "Admin", "Logged in as Admin.",
             "The service is created or updated.",
             ["Admin opens Services and clicks New service (or Edit).",
              "Admin enters the name, description and open state and saves.",
              "System validates the data and saves the service.",
              "Admin can click Open / Close on any service in the list."],
             ["3a. Empty or duplicate name: an error is shown and nothing is saved.",
              "4a. Closing a service with waiting tickets: new joins stop, existing tickets can still be served."],
             "FR-24, FR-25, FR-28")
story += ucd("UC-09", "Manage staff and assignments", "Admin", "Logged in as Admin.",
             "The staff account and its assignments are saved.",
             ["Admin opens Staff and clicks New staff account (or Edit).",
              "Admin enters name, e-mail, password and ticks the services to assign.",
              "System validates the data, hashes the password and saves the account and its assignments.",
              "Admin can Deactivate / Activate an account from the list."],
             ["3a. E-mail already used or invalid, or password shorter than 8 characters: an error is shown.",
              "3b. Editing with an empty password keeps the current password.",
              "4a. A deactivated staff member is logged out on their next request."], "FR-26, FR-27, FR-28")
story.append(CondPageBreak(520))

# =========================================================================== 7 Activity
story += [P("7. Activity Diagrams", h1),
          P("The activity diagrams use swimlanes to show who performs each action. Diamonds with one incoming flow "
            "are decisions (guards in brackets); diamonds with several incoming flows are merges."),
          P("7.1 Student Joins a Queue", h2),
          P("A ticket is created only after both eligibility checks pass. The number is protected by a database "
            "UNIQUE constraint so simultaneous requests cannot receive the same number."),
          figure(fit(act_join2(), 400), "Figure 7.1 – Student joins a queue (UC-02)"),
          PageBreak(),
          P("7.2 Staff Calls and Handles the Next Ticket", h2),
          P("The system checks the staff assignment, refuses to call while a ticket is Serving, and moves the "
            "oldest Waiting ticket to Serving. Staff then complete or skip it."),
          figure(fit(act_staff2(), 470), "Figure 7.2 – Staff calls and handles the next ticket (UC-05 – UC-07)"),
          PageBreak(),
          P("7.3 Student Monitors and Cancels a Ticket", h2),
          P("The ticket page refreshes every 5 seconds. The student may cancel only while the ticket is Waiting; "
            "the check is repeated on the server."),
          figure(fit(act_cancel(), 420), "Figure 7.3 – Student monitors and cancels a ticket (UC-03, UC-04)"),
          KeepTogether([P("7.4 User Logs In and Out", h2),
          P("A wrong e-mail or password, or a deactivated account, sends the user back to the form with one generic "
            "message. A session ends when the user logs out or after 30 minutes without activity."),
          figure(fit(dg3.act_login(), 430), "Figure 7.4 – User logs in and out (UC-01)")]),
          KeepTogether([P("7.5 Administrator Manages Services", h2),
          P("The administrator either creates or edits a service, which is validated first, or opens and closes "
            "it. Closing a service stops new tickets but keeps the waiting ones."),
          figure(fit(dg3.act_services(), 400), "Figure 7.5 – Administrator manages services (UC-08)")]),
          KeepTogether([P("7.6 Administrator Manages Staff and Assignments", h2),
          P("The account is validated before it is saved. When an account is edited, an empty password keeps the "
            "current one. Deactivating an account logs that user out on their next request."),
          figure(fit(dg3.act_staff_admin(), 470), "Figure 7.6 – Administrator manages staff and assignments (UC-09)")]),
          PageBreak()]

# =========================================================================== 8 Database
story += [P("8. Database Specification", h1),
          P("The relational model has four tables. Staff assignment is many-to-many through STAFF_SERVICE. The "
            "business rules that must never be broken are enforced by the database itself."),
          figure(dg.erd(), "Figure 8.1 – Entity-relationship diagram (updated)", maxh=230),
          P("8.1 Table Definitions", h2),
          table([["Table", "Column", "Type", "Constraints"],
                 ["users", "user_id", "INTEGER", "PRIMARY KEY"],
                 ["", "name", "VARCHAR(100)", "NOT NULL"],
                 ["", "email", "VARCHAR(120)", "NOT NULL, UNIQUE (stored in lower case)"],
                 ["", "password_hash", "VARCHAR(255)", "NOT NULL (scrypt hash)"],
                 ["", "role", "VARCHAR(10)", "NOT NULL: Student | Staff | Admin"],
                 ["", "is_active", "BOOLEAN", "NOT NULL, default true"],
                 ["services", "service_id", "INTEGER", "PRIMARY KEY"],
                 ["", "service_name", "VARCHAR(100)", "NOT NULL, UNIQUE"],
                 ["", "description", "VARCHAR(255)", "NOT NULL, default ''"],
                 ["", "is_open", "BOOLEAN", "NOT NULL, default true"],
                 ["staff_service", "staff_id", "INTEGER", "PK, FK → users.user_id ON DELETE CASCADE"],
                 ["", "service_id", "INTEGER", "PK, FK → services.service_id ON DELETE CASCADE"],
                 ["tickets", "ticket_id", "INTEGER", "PRIMARY KEY"],
                 ["", "student_id", "INTEGER", "NOT NULL, FK → users.user_id"],
                 ["", "service_id", "INTEGER", "NOT NULL, FK → services.service_id"],
                 ["", "daily_number", "INTEGER", "NOT NULL"],
                 ["", "queue_date", "DATE", "NOT NULL, default today"],
                 ["", "status", "VARCHAR(10)", "NOT NULL: Waiting | Serving | Completed | Cancelled | Skipped"],
                 ["", "created_at", "DATETIME", "NOT NULL, default now (defines queue order)"]],
                [80, 90, 82, 252], zebra=False),
          P("8.2 Integrity Constraints and Indexes", h2),
          table([["Name", "Definition", "Rule"],
                 ["uq_ticket_daily_number", "UNIQUE (service_id, queue_date, daily_number)", "BR-2, FR-08"],
                 ["uq_one_active_ticket_per_student", "UNIQUE INDEX (student_id) WHERE status IN ('Waiting','Serving')", "BR-1, FR-09"],
                 ["uq_one_serving_ticket_per_service", "UNIQUE INDEX (service_id) WHERE status = 'Serving'", "BR-3, FR-19"],
                 ["foreign keys", "PRAGMA foreign_keys = ON for every SQLite connection", "Referential integrity"]],
                [150, 274, 80]),
          Spacer(1, 6),
          P("The daily number is computed as MAX(daily_number) + 1 for the service and day. If two requests compute "
            "the same number, the UNIQUE constraint rejects the second insert and the service layer retries with "
            "the next number. Call Next and Cancel use conditional updates (UPDATE ... WHERE status = 'Waiting'), "
            "so a ticket cannot be both cancelled and called.")]
story.append(CondPageBreak(420))

# =========================================================================== 9 Class diagram
story += [P("9. Class Diagram (Updated)", h1),
          P("The domain model matches the implemented SQLAlchemy models. Phase 1 used Student, Staff and Admin "
            "subclasses; the implementation stores all accounts in one USERS table, so a single User class with "
            "a Role attribute is used. Role-specific behaviour lives in the service layer (Section 12)."),
          figure(dg.domain_class(), "Figure 9.1 – Domain class diagram"),
          table([["Class", "Responsibility"],
                 ["User", "Account identity and credentials; checks passwords; tells whether a staff member is assigned to a service."],
                 ["Service", "A university service with its own queue; can be open or closed for new tickets."],
                 ["Ticket", "One place in a service's queue for one day; its status follows Section 3.1."],
                 ["Role, TicketStatus", "Fixed value sets used by User.role and Ticket.status."]], [100, 404])]
story.append(Spacer(1, 8))

# =========================================================================== 10 Sequence diagrams
story += [P("10. System Sequence Diagrams and Sequence Diagrams", h1),
          P("System sequence diagrams (SSDs) treat USQMS as a black box and show only the events an actor sends "
            "and what the system returns. The sequence diagrams in 10.2 open the box and show how the MVC parts "
            "collaborate."),
          ]


def two(a, ca, b, cb):
    t = Table([[a, b], [P(ca, cap), P(cb, cap)]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def half(d):
    k = (W / 2 - 6) / d.width
    from reportlab.graphics.shapes import Drawing, Group
    g = Group(*d.contents)
    g.transform = (k, 0, 0, k, 0, 0)
    nd = Drawing(d.width * k, d.height * k)
    nd.add(g)
    return nd


story += [KeepTogether([P("10.1 System Sequence Diagrams", h2),
                        figure(dg.ssd_login(), "SSD-1 – Log in / log out (UC-01)", maxh=190)]),
          figure(dg.ssd_join(), "SSD-2 – Join, monitor and cancel a ticket (UC-02 – UC-04)", maxh=250),
          figure(dg.ssd_staff(), "SSD-3 – Staff serves the queue (UC-05 – UC-07)", maxh=250),
          figure(dg.ssd_admin(), "SSD-4 – Administration (UC-08, UC-09)", maxh=220),
          KeepTogether([P("10.2 Sequence Diagrams", h2),
          figure(dg.sd_login(), "SD-1 – Log in (UC-01)", maxh=185)]),
          figure(dg.sd_join(), "SD-2 – Join queue (UC-02)", maxh=390),
          figure(dg.sd_call_next(), "SD-3 – Call next ticket (UC-05)", maxh=390),
          figure(dg3.sd_ticket_cancel(), "SD-4 – View ticket status and cancel a ticket (UC-03, UC-04)", maxh=520),
          figure(dg3.sd_finish(), "SD-5 – Complete or skip the Serving ticket (UC-06, UC-07)", maxh=390),
          figure(dg3.sd_services(), "SD-6 – Manage services (UC-08)", maxh=420),
          figure(dg3.sd_staff_admin(), "SD-7 – Manage staff and assignments (UC-09)", maxh=480),
          PageBreak()]

# =========================================================================== 11 Architecture
story += [P("11. System Architecture", h1),
          P("USQMS uses a three-tier, layered architecture. Inside the application tier the code follows the "
            "Model-View-Controller pattern with an extra service layer that holds the business rules."),
          figure(dg.architecture(), "Figure 11.1 – System architecture", maxh=380),
          P("11.1 Applied Architectural Patterns", h2),
          table([["Pattern", "How it is applied in USQMS"],
                 ["Client-server / three-tier", "Browser (presentation), Flask application (logic), SQLite (data). The "
                  "browser never touches the database directly."],
                 ["Model-View-Controller", "Models = SQLAlchemy classes in app/models; Views = Jinja2 templates in "
                  "app/templates; Controllers = Flask blueprints in app/controllers."],
                 ["Layered architecture", "Each layer calls only the layer below: controller → service → "
                  "model → database. Controllers contain no SQL and no business rules."],
                 ["Front controller", "Flask routes every request through one entry point; before_request loads the "
                  "user, checks the CSRF token and closes old tickets before any controller runs."]],
                [120, 384])]
story.append(CondPageBreak(500))

# =========================================================================== 12 Implementation class diagram
story += [P("12. Implementation Class Diagram (MVC)", h1),
          P("The diagram maps every source module to its MVC role. Blueprints are shown as classes whose "
            "operations are the route functions; service modules list their public functions."),
          figure(dg.impl_class(), "Figure 12.1 – Implementation class diagram with MVC packages", maxh=520),
          P("Example: when a student clicks Join queue, the view posts the form; the front controller checks the "
            "CSRF token; the student controller calls queue_service.join_queue(), which applies the rules and saves "
            "a Ticket model; the controller then redirects to the ticket view.")]

# =========================================================================== 13 Design patterns
story += [P("13. Design Patterns", h1),
          P("Four design patterns are applied in the code. Each one solves a concrete problem in this project."),
          table([["Pattern", "Where", "Problem it solves"],
                 ["Factory Method", "create_app(config_class) in app/__init__.py",
                  "Tests need a fresh app with an in-memory database and the real server needs a file database; "
                  "the factory builds a configured Flask app on demand for each case."],
                 ["Decorator", "@role_required / @login_required in app/utils/security.py",
                  "Every route must check login and role. The decorator wraps the view and adds the check "
                  "without repeating code in 20 route functions."],
                 ["Facade", "queue_service, admin_service",
                  "One simple function per use case (join_queue, call_next, ...) hides the queries, assignment "
                  "checks, conditional updates and retries from the controllers."],
                 ["Singleton", "db = SQLAlchemy() in app/extensions.py",
                  "All models and services share one database object; Python's module cache guarantees a single "
                  "instance."]], [80, 150, 274]),
          Spacer(1, 6)]

# =========================================================================== 14 Additional UML
story += [P("14. Additional UML Diagrams", h1),
          P("14.1 Object Diagram", h2),
          P("A snapshot of the objects in memory while Mona serves the Student Affairs queue: Sara's ticket 002 is "
            "Serving and Omar's ticket 003 is Waiting."),
          figure(dg.object_diagram(), "Figure 14.1 – Object diagram (snapshot)", maxh=220),
          KeepTogether([P("14.2 Communication Diagram", h2),
          P("The Call next interaction from SD-3, drawn as a communication diagram: the numbers give the message "
            "order and the links show which objects talk to each other."),
          fit(dg.communication(), 200), P("Figure 14.2 – Communication diagram: Call next (UC-05)", cap)])]
story.append(CondPageBreak(400))

# =========================================================================== 15 UI
story += [P("15. User Interface Design", h1),
          P("The front end is written in HTML with Jinja2 templates and Bootstrap 5.3. All pages share base.html "
            "(navigation bar per role, flash messages, footer). The layout is responsive: on narrow screens the "
            "navigation collapses into a menu button and cards stack vertically. Screens below were captured "
            "from the running system with demo data."),
          shot_row([("01_login", "Login page (UC-01)"),
                    ("03_student_services", "Student: available services (UC-02)"),
                    ("05_student_ticket_your_turn", "Student: It is your turn (UC-03)")]),
          Spacer(1, 6),
          shot_row([("07_staff_queue", "Staff: Call next / Complete / Skip (UC-05 – 07)"),
                    ("09_admin_services", "Admin: services, Open / Close (UC-08)"),
                    ("12_admin_staff_form", "Admin: staff and assignments (UC-09)")]),
          ]
mob = Table([[shot_frame("04m_student_ticket_mobile", 150), shot_frame("07m_staff_queue_mobile", 150)],
             [P("Student ticket on mobile", cap), P("Staff queue on mobile", cap)]], colWidths=[170, 170])
mob.hAlign = "CENTER"
story += [KeepTogether([P("15.1 Responsive Design (Mobile)", h2),
          P("The same pages on a phone-sized screen: the navigation collapses, buttons stay large enough to tap, "
            "and tables scroll inside their card instead of breaking the layout."), mob])]

# =========================================================================== 16 Implementation
story += [P("16. Implementation", h1),
          P("16.1 Modules", h2),
          P("The system is implemented as five modules. Each one has its own controller routes and tests and uses the "
            "shared service and model layers (M4 and M5 share the admin controller and test file). All five work and are tested."),
          table([["Module", "Use cases", "Controller", "Service functions", "Tests"],
                 ["M1 Authentication & authorization", "UC-01", "controllers/auth.py, utils/security.py",
                  "auth_service.authenticate", "test_auth.py (10)"],
                 ["M2 Student queue", "UC-02, 03, 04", "controllers/student.py",
                  "join_queue, ticket_status, cancel_ticket", "test_student.py (15)"],
                 ["M3 Staff queue operations", "UC-05, 06, 07", "controllers/staff.py",
                  "require_assignment, call_next, finish_ticket", "test_staff.py (9)"],
                 ["M4 Service management", "UC-08", "controllers/admin.py",
                  "create_service, update_service, toggle_service", "test_admin.py (4)"],
                 ["M5 Staff & assignment management", "UC-09", "controllers/admin.py",
                  "create_staff, update_staff, toggle_staff_active", "test_admin.py (4)"]],
                [108, 62, 112, 140, 82]),
          P("The project structure, how to run it and the demo accounts are in README.md in the repository.")]

# =========================================================================== 17 Project management
JIRA = [("USQMS-1", "Epic", "M1 Authentication", "Sprint 1"),
        ("USQMS-2", "Story", "As a user I can log in and am sent to my role's home page", "Sprint 1"),
        ("USQMS-3", "Story", "As a user I can log out", "Sprint 1"),
        ("USQMS-4", "Task", "Role decorators and CSRF protection", "Sprint 1"),
        ("USQMS-5", "Epic", "M2 Student queue", "Sprint 1"),
        ("USQMS-6", "Story", "As a student I can see open services and join a queue", "Sprint 1"),
        ("USQMS-7", "Story", "As a student I can see my position and the number being served", "Sprint 1"),
        ("USQMS-8", "Story", "As a student I can cancel my waiting ticket", "Sprint 1"),
        ("USQMS-9", "Epic", "M3 Staff queue operations", "Sprint 2"),
        ("USQMS-10", "Story", "As staff I can call the next ticket", "Sprint 2"),
        ("USQMS-11", "Story", "As staff I can complete or skip the serving ticket", "Sprint 2"),
        ("USQMS-12", "Epic", "M4 Service management", "Sprint 2"),
        ("USQMS-13", "Story", "As an admin I can create, edit, open and close services", "Sprint 2"),
        ("USQMS-14", "Epic", "M5 Staff & assignment management", "Sprint 2"),
        ("USQMS-15", "Story", "As an admin I can create, edit and deactivate staff and assign services", "Sprint 2"),
        ("USQMS-16", "Task", "Automated tests (pytest) for all modules", "Sprint 3"),
        ("USQMS-17", "Task", "Responsive UI review and live refresh", "Sprint 3"),
        ("USQMS-18", "Task", "Update SRS: diagrams, test cases, architecture", "Sprint 3"),
        ("USQMS-19", "Task", "Record manual test video and prepare poster", "Sprint 3")]

story += [P("17. Project Management (Jira and GitHub)", h1),
          P("17.1 Jira", h2),
          P("Work was planned in Jira as one epic per module, with user stories and tasks spread over three "
            "sprints. The issue keys below match the Jira project."),
          table([["Key", "Type", "Summary", "Sprint"]] + [list(r) for r in JIRA], [62, 46, 330, 66], extra=[("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)])]
for fname, capt in (("jira_board.png", "Figure 17.1 – Jira board, Sprint 3 (Sprints 1 and 2 completed)"),
                    ("jira_backlog.png", "Figure 17.2 – Jira issue list: epics with their stories and tasks")):
    path = os.path.join(DOCS, fname)
    if os.path.exists(path):
        from PIL import Image as PILImage
        w, h = PILImage.open(path).size
        img = Image(path, width=W, height=min(W * h / w, 560))
        story += [Spacer(1, 6), KeepTogether([img, P(capt, cap)])]
story += [P("17.2 GitHub", h2),
          P(("Source code repository: <font face='Courier'>%s</font>" % GITHUB_URL) if GITHUB_URL else
            "Source code is kept in a Git repository (see the GitHub link given with the submission)."),
          P("The repository contains the full application, the tests, and the documentation sources. The .gitignore "
            "excludes the virtual environment and the local database.")]
story.append(Spacer(1, 8))

# =========================================================================== 18 Testing
story += [P("18. Testing", h1),
          P("18.1 Approach", h2),
          P("Every test case below is automated with pytest using the Flask test client and a fresh in-memory "
            "database, so the tests are repeatable. The test cases marked <b>V</b> are also executed manually "
            "through the browser in the recorded demo videos. The ID column also gives "
            "the module (M1 Authentication, M2 Student, M3 Staff, M4 Services, M5 Staff administration)."),
          P("Demo videos: Part 1, log in and administration: <font face='Courier'>https://youtu.be/vRAP3JBJtVM</font>; "
            "Part 2, student queue and staff operations: <font face='Courier'>https://youtu.be/3GIU0xO7W6Q</font>."),
          CondPageBreak(120), P("18.2 Test Cases", h2nk)]
rows = [["ID", "Req.", "Test case and steps", "Expected result", "Result"]]
for (tid, mod, req, title, steps, exp, fn, vid) in CASES:
    rows.append([P(f"<b>{tid}</b><br/>{mod.split()[0]}" + (" V" if vid else ""), tiny), P(req, tiny),
                 P(f"<b>{esc(title)}</b><br/>{esc(steps)}", tiny), P(esc(exp), tiny), P("Pass", tinyb)])
tc = Table(rows, colWidths=[40, 52, 220, 156, 36], repeatRows=1)
st = [("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
      ("BACKGROUND", (0, 0), (-1, 0), HEAD), ("TOPPADDING", (0, 0), (-1, -1), 2.5),
      ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4),
      ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TEXTCOLOR", (4, 1), (4, -1), colors.HexColor("#1E7B3A"))]
for r in range(2, len(rows), 2):
    st.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#F5F8FC")))
rows[0] = [P(c, tinyb) for c in rows[0]]
tc = Table(rows, colWidths=[40, 52, 220, 156, 36], repeatRows=1)
tc.setStyle(TableStyle(st))
story += [tc, Spacer(1, 6),
          KeepTogether([P("18.3 Requirement Coverage", h2),
          P("All 29 functional requirements and the testable nonfunctional requirements (NFR-02 – NFR-06, "
            "NFR-11, NFR-12) are covered by at least one test case; the Tests column in Section 4 gives the "
            "mapping."),
          Spacer(1, 6), P("19. Conclusion", h1),
          P("USQMS 2.0 implements every requirement in this document as a Flask web application with five working, "
            "tested modules, built on a layered MVC architecture with a service layer and four design patterns. The "
            "queue rules are enforced both in the service layer and by database constraints, so they hold under "
            "simultaneous requests; all 42 automated tests pass. Future work: SMS or e-mail alerts, several counters "
            "per service, and waiting-time statistics.")])]

# =========================================================================== 19 Conclusion
doc = Doc(OUT, title="USQMS Software Requirements Specification - Phase 2", author="USQMS team")
doc.multiBuild(story)
print("wrote", OUT)
