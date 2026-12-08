"""Module 3 - Staff queue operations (UC-05 call next, UC-06 complete, UC-07 skip)."""
from flask import Blueprint, flash, g, jsonify, redirect, render_template, url_for

from ..models import Role, TicketStatus
from ..services import QueueError, queue_service
from ..utils.security import role_required

bp = Blueprint("staff", __name__, url_prefix="/staff")


@bp.route("/")
@role_required(Role.STAFF)
def dashboard():
    cards = []
    for service in g.user.services:
        serving = queue_service.serving_ticket(service.service_id)
        cards.append({"service": service, "waiting": queue_service.waiting_count(service.service_id),
                      "serving": serving})
    return render_template("staff/dashboard.html", cards=cards)


@bp.route("/queue/<int:service_id>")
@role_required(Role.STAFF)
def queue(service_id):
    service = queue_service.require_assignment(g.user, service_id)
    return render_template("staff/queue.html", **queue_service.queue_snapshot(service))


@bp.route("/queue/<int:service_id>/status")
@role_required(Role.STAFF)
def queue_status(service_id):
    """JSON polled by static/js/live.js; the page reloads when `version` changes."""
    service = queue_service.require_assignment(g.user, service_id)
    snap = queue_service.queue_snapshot(service)
    return jsonify({
        "version": snap["version"],
        "serving": snap["serving"].display_number if snap["serving"] else None,
        "waiting": [t.display_number for t in snap["waiting"]],
    })


@bp.route("/queue/<int:service_id>/next", methods=["POST"])
@role_required(Role.STAFF)
def call_next(service_id):
    try:
        t = queue_service.call_next(g.user, service_id)
        flash(f"Now serving ticket {t.display_number} ({t.student.name}).", "success")
    except QueueError as e:
        flash(str(e), e.category)
    return redirect(url_for("staff.queue", service_id=service_id))


def _finish(service_id, outcome, verb):
    try:
        t = queue_service.finish_ticket(g.user, service_id, outcome)
        flash(f"Ticket {t.display_number} {verb}.", "success" if outcome == TicketStatus.COMPLETED
              else "secondary")
    except QueueError as e:
        flash(str(e), e.category)
    return redirect(url_for("staff.queue", service_id=service_id))


@bp.route("/queue/<int:service_id>/complete", methods=["POST"])
@role_required(Role.STAFF)
def complete(service_id):
    return _finish(service_id, TicketStatus.COMPLETED, "marked as completed")


@bp.route("/queue/<int:service_id>/skip", methods=["POST"])
@role_required(Role.STAFF)
def skip(service_id):
    return _finish(service_id, TicketStatus.SKIPPED, "skipped")
