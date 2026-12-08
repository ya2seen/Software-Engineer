"""Modules 4 and 5 - Administration (UC-08 services, UC-09 staff and assignments)."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Role, Service, User
from ..services import ValidationError, admin_service, queue_service
from ..utils.security import role_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@role_required(Role.ADMIN)
def dashboard():
    return render_template("admin/dashboard.html", stats=admin_service.dashboard_stats())


# --------------------------------------------------------------------------- services (UC-08)
@bp.route("/services")
@role_required(Role.ADMIN)
def services():
    rows = [(s, queue_service.waiting_count(s.service_id)) for s in admin_service.list_services()]
    return render_template("admin/services.html", rows=rows)


@bp.route("/services/new", methods=["GET", "POST"])
@role_required(Role.ADMIN)
def service_new():
    form = request.form
    if request.method == "POST":
        try:
            s = admin_service.create_service(form.get("name"), form.get("description"),
                                             form.get("is_open") == "on")
            flash(f"Service \"{s.service_name}\" created.", "success")
            return redirect(url_for("admin.services"))
        except ValidationError as e:
            flash(str(e), "danger")
    return render_template("admin/service_form.html", service=None, form=form)


def _get_service(service_id) -> Service:
    return db.session.get(Service, service_id) or abort(404)


@bp.route("/services/<int:service_id>/edit", methods=["GET", "POST"])
@role_required(Role.ADMIN)
def service_edit(service_id):
    service = _get_service(service_id)
    form = request.form
    if request.method == "POST":
        try:
            admin_service.update_service(service, form.get("name"), form.get("description"),
                                         form.get("is_open") == "on")
            flash("Service updated.", "success")
            return redirect(url_for("admin.services"))
        except ValidationError as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("admin/service_form.html", service=service, form=form)


@bp.route("/services/<int:service_id>/toggle", methods=["POST"])
@role_required(Role.ADMIN)
def service_toggle(service_id):
    s = admin_service.toggle_service(_get_service(service_id))
    flash(f"{s.service_name} is now {'open' if s.is_open else 'closed'}.", "info")
    return redirect(url_for("admin.services"))


# --------------------------------------------------------------------------- staff (UC-09)
@bp.route("/staff")
@role_required(Role.ADMIN)
def staff():
    return render_template("admin/staff.html", staff=admin_service.list_staff())


@bp.route("/staff/new", methods=["GET", "POST"])
@role_required(Role.ADMIN)
def staff_new():
    form = request.form
    if request.method == "POST":
        try:
            u = admin_service.create_staff(form.get("name"), form.get("email"),
                                           form.get("password"), form.getlist("services"))
            flash(f"Staff account for {u.name} created.", "success")
            return redirect(url_for("admin.staff"))
        except ValidationError as e:
            flash(str(e), "danger")
    return render_template("admin/staff_form.html", member=None, form=form,
                           all_services=admin_service.list_services())


def _get_staff(user_id) -> User:
    user = db.session.get(User, user_id)
    if user is None or user.role != Role.STAFF:
        abort(404)
    return user


@bp.route("/staff/<int:user_id>/edit", methods=["GET", "POST"])
@role_required(Role.ADMIN)
def staff_edit(user_id):
    member = _get_staff(user_id)
    form = request.form
    if request.method == "POST":
        try:
            admin_service.update_staff(member, form.get("name"), form.get("email"),
                                       form.get("password"), form.getlist("services"),
                                       form.get("is_active") == "on")
            flash("Staff account updated.", "success")
            return redirect(url_for("admin.staff"))
        except ValidationError as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("admin/staff_form.html", member=member, form=form,
                           all_services=admin_service.list_services())


@bp.route("/staff/<int:user_id>/toggle", methods=["POST"])
@role_required(Role.ADMIN)
def staff_toggle(user_id):
    u = admin_service.toggle_staff_active(_get_staff(user_id))
    flash(f"{u.name} is now {'active' if u.is_active else 'deactivated'}.", "info")
    return redirect(url_for("admin.staff"))
