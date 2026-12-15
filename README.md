# USQMS – University Student Queue Management System

A web application for university service counters such as Student Affairs and the Finance Office.

- **Students** take a virtual ticket, see how many tickets are ahead of them, and are told when it is their turn.
- **Staff** call the next ticket, then complete or skip it.
- **Administrators** manage the services and the staff accounts.

Stack: Python 3.12, Flask 3.1, SQLAlchemy 2.0 with SQLite, Jinja2, and Bootstrap 5.3. Tests use pytest (42 tests).

## Team

| Name | Student ID |
|------|------------|
| Sameh Hassan Rafet | 692400159 |
| Yassin Amr Kotb | 692400629 |
| Yousef Mohamed Sayed | 692400265 |
| Youssef Mohsen Khairy | 622500010 |
| Khaled Tokal Ali | 622500011 |
| Yassin Zakaria Farouk | 692400164 |

## Demo videos

- Part 1 – Log in and administration: https://youtu.be/vRAP3JBJtVM
- Part 2 – Student queue and staff operations: https://youtu.be/3GIU0xO7W6Q

## Run it

Run these in PowerShell, inside this folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flask --app run seed --reset
python run.py
```

Then open http://127.0.0.1:5000.

Every demo account uses the password `Password123`. The accounts are:

- admin@usqms.edu
- mona.staff@usqms.edu and karim.staff@usqms.edu
- yassin@, sara@, omar@, nour@ and ahmed@student.usqms.edu

Run the tests:

```powershell
python -m pytest -v
```

## Project layout

```
config.py              Config / TestConfig (session lifetime, CSRF switch, DB path)
run.py                 entry point: app = create_app()
app/__init__.py        create_app() – the application factory
app/extensions.py      db = SQLAlchemy()  (the single shared instance)
app/seed.py            demo data + "flask seed" command
app/models/            MODEL  – User, Service, Ticket (+ staff_service link table)
app/services/          SERVICE LAYER – all business rules (queue_service, admin_service, auth_service)
app/controllers/       CONTROLLER – Flask blueprints: auth, student, staff, admin
app/templates/         VIEW – Jinja2 + Bootstrap pages
app/static/js/live.js  polls the status JSON every 5 s and reloads when it changes
app/utils/security.py  login_required / role_required decorators, CSRF token
tests/                 pytest – one file per module, test names match TC-01 .. TC-42
docs/                  SRS PDF, screenshots, Jira CSV, test video script
```

## How one request travels (useful in the discussion)

This example follows a student who clicks **Join queue**:

1. **View.** `student/services.html` posts a form to `/student/join/<service_id>`. The form includes a hidden CSRF token.
2. **Before the request.** `app/__init__.py` makes three checks:
   - It compares the CSRF token with the one stored in the session.
   - It loads the logged-in user.
   - It closes any tickets left over from earlier days (BR-8).
3. **Controller.** `@role_required("Student")` refuses anyone who is not a student. Then `controllers/student.py` calls `queue_service.join_queue()`.
4. **Service layer.** `join_queue` checks that the service exists and is open, and that the student has no active ticket. The new ticket's number is the highest number for today plus one.
5. **Model and database.** The ticket is inserted.
   - If two students press Join at the same moment, `UNIQUE(service_id, queue_date, daily_number)` rejects one of the two inserts. The loop then tries again with the next number.
   - A partial unique index blocks a second active ticket for the same student.
6. **Back to the view.** The controller flashes "Ticket 001 created" and redirects to `/student/ticket`.



