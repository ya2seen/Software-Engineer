"""Login, role checks and CSRF protection.

`login_required` and `role_required` use the DECORATOR pattern: they wrap a view
function and add the security check without changing the view's own code.
"""
import secrets
from functools import wraps

from flask import abort, current_app, flash, g, redirect, request, session, url_for
from markupsafe import Markup

from ..extensions import db
from ..models import Role, User


def load_current_user():
    """Runs before every request: put the logged-in user (or None) in g.user."""
    user_id = session.get("user_id")
    g.user = db.session.get(User, user_id) if user_id else None
    if g.user is not None and not g.user.is_active:   # deactivated while logged in
        session.clear()
        g.user = None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    """FR-05 / NFR-05: checked on the server for every protected request."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("auth.login"))
            if g.user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def home_url_for(user) -> str:
    """FR-03: each role has its own home page."""
    return {
        Role.STUDENT: url_for("student.services"),
        Role.STAFF: url_for("staff.dashboard"),
        Role.ADMIN: url_for("admin.dashboard"),
    }[user.role]


# --------------------------------------------------------------------------- CSRF
def csrf_token() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def csrf_field() -> Markup:
    return Markup(f'<input type="hidden" name="csrf_token" value="{csrf_token()}">')


def check_csrf():
    """Reject any POST that does not carry this session's token."""
    if request.method == "POST" and current_app.config.get("CSRF_ENABLED", True):
        sent = request.form.get("csrf_token", "")
        if not sent or not secrets.compare_digest(sent, session.get("_csrf", "")):
            abort(400, description="The form expired. Please go back, refresh and try again.")
