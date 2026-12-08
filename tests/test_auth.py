"""Module 1 - Authentication and authorization (FR-01 .. FR-05, NFR-03, NFR-05)."""
from app.extensions import db
from app.models import User
from tests.conftest import login


def test_tc01_student_login_goes_to_services(client, data):
    r = login(client, "s1@test.edu")
    assert r.request.path == "/student/services"
    assert b"Welcome, Student One" in r.data


def test_tc02_staff_and_admin_go_to_their_home(client, data):
    assert login(client, "mona@test.edu").request.path == "/staff/"
    client.post("/logout")
    assert login(client, "admin@test.edu").request.path == "/admin/"


def test_tc03_wrong_password_shows_generic_error(client, data):
    r = login(client, "s1@test.edu", "wrong-password")
    assert r.request.path == "/login"
    assert b"Invalid e-mail or password." in r.data


def test_tc04_unknown_email_shows_same_error(client, data):
    r = login(client, "nobody@test.edu")
    assert b"Invalid e-mail or password." in r.data


def test_tc05_deactivated_account_cannot_log_in(client, data):
    data["mona"].is_active = False
    db.session.commit()
    r = login(client, "mona@test.edu")
    assert b"Invalid e-mail or password." in r.data


def test_tc06_logout_ends_session(client, data):
    login(client, "s1@test.edu")
    client.post("/logout")
    r = client.get("/student/services")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_tc07_protected_page_requires_login(client, data):
    for url in ("/student/ticket", "/staff/", "/admin/services"):
        r = client.get(url)
        assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_tc08_wrong_role_gets_403(as_user, data):
    c = as_user("s1@test.edu")
    assert c.get("/admin/").status_code == 403
    assert c.get("/staff/").status_code == 403
    c = as_user("mona@test.edu")
    assert c.get("/admin/staff").status_code == 403
    assert c.post(f"/student/join/{data['affairs'].service_id}").status_code == 403


def test_tc09_passwords_are_hashed(data):
    user = db.session.get(User, data["s1"].user_id)
    assert user.password_hash != "Password123"
    assert user.password_hash.startswith(("scrypt:", "pbkdf2:"))


def test_tc10_csrf_token_required_when_enabled(app, client, data):
    app.config["CSRF_ENABLED"] = True
    r = client.post("/login", data={"email": "s1@test.edu", "password": "Password123"})
    assert r.status_code == 400
