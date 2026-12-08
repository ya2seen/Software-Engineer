"""Module 1 - Authentication (UC-01)."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from ..services import auth_service
from ..utils.security import home_url_for

bp = Blueprint("auth", __name__)


@bp.route("/")
def index():
    if g.user:
        return redirect(home_url_for(g.user))
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user and request.method == "GET":
        return redirect(home_url_for(g.user))
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "")
        user = auth_service.authenticate(email, request.form.get("password", ""))
        if user:
            session.clear()                     # new session id after login
            session.permanent = True
            session["user_id"] = user.user_id
            flash(f"Welcome, {user.name}.", "success")
            return redirect(home_url_for(user))
        flash("Invalid e-mail or password.", "danger")   # FR-02: generic message
    return render_template("auth/login.html", email=email)


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
