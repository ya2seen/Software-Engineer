"""Module 1 - Authentication."""
from sqlalchemy import select

from ..extensions import db
from ..models import User


def authenticate(email: str, password: str):
    """Return the user for valid credentials, otherwise None (FR-01, FR-02).

    Inactive accounts are treated exactly like wrong passwords, so the error
    message never reveals which part was wrong.
    """
    email = (email or "").strip().lower()
    user = db.session.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None or not user.is_active or not user.check_password(password or ""):
        return None
    return user
