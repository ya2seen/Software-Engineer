"""Demo data.  Run:  flask --app run seed   (add --reset to wipe the database first).

All accounts below are TEST accounts for the classroom demo only.
"""
import click

from .extensions import db
from .models import Role, Service, User

DEMO_PASSWORD = "Password123"

SERVICES = [
    ("Student Affairs", "Enrollment letters, ID cards and general student requests.", True),
    ("Registration Office", "Course registration, add/drop and transcripts.", True),
    ("Finance Office", "Tuition fees, installments and refunds.", True),
    ("IT Help Desk", "University e-mail, Wi-Fi and LMS account problems.", False),
]

USERS = [
    # name, email, role, services (for staff)
    ("System Admin", "admin@usqms.edu", Role.ADMIN, []),
    ("Mona Adel", "mona.staff@usqms.edu", Role.STAFF, ["Student Affairs", "Registration Office"]),
    ("Karim Hassan", "karim.staff@usqms.edu", Role.STAFF, ["Finance Office"]),
    ("Yassin Amr", "yassin@student.usqms.edu", Role.STUDENT, []),
    ("Sara Ali", "sara@student.usqms.edu", Role.STUDENT, []),
    ("Omar Khaled", "omar@student.usqms.edu", Role.STUDENT, []),
    ("Nour Mostafa", "nour@student.usqms.edu", Role.STUDENT, []),
    ("Ahmed Samir", "ahmed@student.usqms.edu", Role.STUDENT, []),
]


def seed_demo_data():
    services = {}
    for name, desc, is_open in SERVICES:
        s = Service(service_name=name, description=desc, is_open=is_open)
        db.session.add(s)
        services[name] = s
    for name, email, role, assigned in USERS:
        u = User(name=name, email=email, role=role, is_active=True)
        u.set_password(DEMO_PASSWORD)
        u.services = [services[n] for n in assigned]
        db.session.add(u)
    db.session.commit()


def register_cli(app):
    @app.cli.command("seed")
    @click.option("--reset", is_flag=True, help="Delete all data first.")
    def seed_command(reset):
        if reset:
            db.drop_all()
            db.create_all()
        if User.query.first():
            click.echo("Database already has data. Use --reset to start over.")
            return
        seed_demo_data()
        click.echo(f"Demo data created. Every demo account uses the password: {DEMO_PASSWORD}")
