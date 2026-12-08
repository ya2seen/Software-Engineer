import pytest

from app import create_app
from app.extensions import db
from app.models import Role, Service, User
from config import TestConfig

PASSWORD = "Password123"


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def make_user(name, email, role, services=(), active=True):
    u = User(name=name, email=email, role=role, is_active=active)
    u.set_password(PASSWORD)
    u.services = list(services)
    db.session.add(u)
    db.session.commit()
    return u


@pytest.fixture
def data(app):
    """Two open services, one closed service, an admin, two staff and three students."""
    affairs = Service(service_name="Student Affairs", description="Letters", is_open=True)
    finance = Service(service_name="Finance Office", description="Fees", is_open=True)
    it = Service(service_name="IT Help Desk", description="Accounts", is_open=False)
    db.session.add_all([affairs, finance, it])
    db.session.commit()
    return {
        "affairs": affairs, "finance": finance, "it": it,
        "admin": make_user("Admin", "admin@test.edu", Role.ADMIN),
        "mona": make_user("Mona", "mona@test.edu", Role.STAFF, [affairs, it]),
        "karim": make_user("Karim", "karim@test.edu", Role.STAFF, [finance]),
        "s1": make_user("Student One", "s1@test.edu", Role.STUDENT),
        "s2": make_user("Student Two", "s2@test.edu", Role.STUDENT),
        "s3": make_user("Student Three", "s3@test.edu", Role.STUDENT),
    }


def login(client, email, password=PASSWORD):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)


@pytest.fixture
def as_user(client):
    """as_user('s1@test.edu') logs that user in and returns the client."""
    def _login(email):
        client.post("/logout")
        login(client, email)
        return client
    return _login
