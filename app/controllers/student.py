"""Module 2 - Student queue (UC-02 join, UC-03 view, UC-04 cancel)."""
from flask import Blueprint, flash, g, jsonify, redirect, render_template, url_for

from ..models import Role
from ..services import QueueError, queue_service
from ..utils.security import role_required

bp = Blueprint("student", __name__, url_prefix="/student")


@bp.route("/services")
@role_required(Role.STUDENT)
def services():
    return render_template("student/services.html",
                           services=queue_service.open_services_with_counts(),
                           active=queue_service.active_ticket_for(g.user))


@bp.route("/join/<int:service_id>", methods=["POST"])
@role_required(Role.STUDENT)
def join(service_id):
    try:
        ticket = queue_service.join_queue(g.user, service_id)
    except QueueError as e:
        flash(str(e), e.category)
        return redirect(url_for("student.services"))
    flash(f"Ticket {ticket.display_number} created for {ticket.service.service_name}.", "success")
    return redirect(url_for("student.ticket"))


@bp.route("/ticket")
@role_required(Role.STUDENT)
def ticket():
    active = queue_service.active_ticket_for(g.user)
    return render_template("student/ticket.html", ticket=active,
                           info=queue_service.ticket_status(active),
                           last=None if active else queue_service.latest_ticket_today(g.user))


@bp.route("/ticket/status")
@role_required(Role.STUDENT)
def ticket_status():
    """JSON polled every few seconds by static/js/live.js (NFR-02)."""
    return jsonify(queue_service.ticket_status(queue_service.active_ticket_for(g.user)))


@bp.route("/ticket/<int:ticket_id>/cancel", methods=["POST"])
@role_required(Role.STUDENT)
def cancel(ticket_id):
    try:
        t = queue_service.cancel_ticket(g.user, ticket_id)
        flash(f"Ticket {t.display_number} was cancelled.", "info")
    except QueueError as e:
        flash(str(e), e.category)
    return redirect(url_for("student.ticket"))
