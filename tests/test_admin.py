"""Modules 4 and 5 - Administration (FR-24 .. FR-28)."""
from app.extensions import db
from app.models import Role, Service, User
from app.services import queue_service
from tests.conftest import login


def test_tc35_admin_creates_service(as_user, data):
    r = as_user("admin@test.edu").post("/admin/services/new", follow_redirects=True,
                                       data={"name": "Library", "description": "Books", "is_open": "on"})
    assert b"Service &#34;Library&#34; created." in r.data or b'Service "Library" created.' in r.data
    assert Service.query.filter_by(service_name="Library", is_open=True).count() == 1


def test_tc36_duplicate_service_name_rejected(as_user, data):
    r = as_user("admin@test.edu").post("/admin/services/new", follow_redirects=True,
                                       data={"name": "student affairs"})
    assert b"already exists" in r.data
    assert Service.query.count() == 3


def test_tc37_admin_edits_service(as_user, data):
    sid = data["finance"].service_id
    as_user("admin@test.edu").post(f"/admin/services/{sid}/edit",
                                   data={"name": "Finance", "description": "Fees and refunds", "is_open": "on"})
    s = db.session.get(Service, sid)
    assert (s.service_name, s.description) == ("Finance", "Fees and refunds")


def test_tc38_closing_service_keeps_existing_tickets(as_user, data):
    t = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    as_user("admin@test.edu").post(f"/admin/services/{data['affairs'].service_id}/toggle")
    assert db.session.get(Service, data["affairs"].service_id).is_open is False
    # new students are refused ...
    r = as_user("s2@test.edu").post(f"/student/join/{data['affairs'].service_id}", follow_redirects=True)
    assert b"is closed for new tickets" in r.data
    # ... but staff can still serve the ticket already in the queue
    assert queue_service.call_next(data["mona"], data["affairs"].service_id).ticket_id == t.ticket_id


def test_tc39_admin_creates_staff_with_assignments(client, as_user, data):
    c = as_user("admin@test.edu")
    c.post("/admin/staff/new", data={"name": "Laila", "email": "laila@test.edu", "password": "Secret123",
                                     "services": [str(data["affairs"].service_id), str(data["finance"].service_id)]})
    laila = User.query.filter_by(email="laila@test.edu").one()
    assert laila.role == Role.STAFF
    assert {s.service_name for s in laila.services} == {"Student Affairs", "Finance Office"}
    c.post("/logout")
    assert login(client, "laila@test.edu", "Secret123").request.path == "/staff/"


def test_tc40_staff_validation(as_user, data):
    c = as_user("admin@test.edu")
    r = c.post("/admin/staff/new", follow_redirects=True,
               data={"name": "X", "email": "mona@test.edu", "password": "Secret123"})
    assert b"already uses this e-mail" in r.data
    r = c.post("/admin/staff/new", follow_redirects=True,
               data={"name": "X", "email": "x@test.edu", "password": "short"})
    assert b"at least 8 characters" in r.data


def test_tc41_admin_changes_assignments(as_user, data):
    mid = data["mona"].user_id
    as_user("admin@test.edu").post(f"/admin/staff/{mid}/edit", data={
        "name": "Mona", "email": "mona@test.edu", "password": "",
        "services": [str(data["finance"].service_id)], "is_active": "on"})
    mona = db.session.get(User, mid)
    assert [s.service_name for s in mona.services] == ["Finance Office"]
    assert mona.check_password("Password123")          # empty password kept the old one


def test_tc42_deactivated_staff_is_logged_out(client, as_user, data):
    c = as_user("mona@test.edu")
    assert c.get("/staff/").status_code == 200
    data["mona"].is_active = False
    db.session.commit()
    r = c.get("/staff/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]
