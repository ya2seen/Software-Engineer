"""Module 3 - Staff queue operations (FR-17 .. FR-23)."""
import pytest

from app.extensions import db
from app.models import Ticket, TicketStatus
from app.services import AccessDenied, QueueError, queue_service


def queue_url(service, action=""):
    return f"/staff/queue/{service.service_id}" + (f"/{action}" if action else "")


def test_tc26_staff_sees_only_assigned_services(as_user, data):
    r = as_user("mona@test.edu").get("/staff/")
    assert b"Student Affairs" in r.data and b"IT Help Desk" in r.data
    assert b"Finance Office" not in r.data


def test_tc27_call_next_takes_oldest_waiting(as_user, data):
    first = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    queue_service.join_queue(data["s2"], data["affairs"].service_id)
    r = as_user("mona@test.edu").post(queue_url(data["affairs"], "next"), follow_redirects=True)
    assert b"Now serving ticket 001" in r.data
    assert db.session.get(Ticket, first.ticket_id).status == TicketStatus.SERVING


def test_tc28_cannot_call_while_one_is_serving(data):
    queue_service.join_queue(data["s1"], data["affairs"].service_id)
    queue_service.join_queue(data["s2"], data["affairs"].service_id)
    queue_service.call_next(data["mona"], data["affairs"].service_id)
    with pytest.raises(QueueError, match="still being served"):
        queue_service.call_next(data["mona"], data["affairs"].service_id)
    serving = Ticket.query.filter_by(status=TicketStatus.SERVING).count()
    assert serving == 1


def test_tc29_empty_queue_message(as_user, data):
    r = as_user("mona@test.edu").post(queue_url(data["affairs"], "next"), follow_redirects=True)
    assert b"The queue is empty" in r.data
    assert Ticket.query.count() == 0


def test_tc30_complete_serving_ticket(as_user, data):
    t = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    queue_service.call_next(data["mona"], data["affairs"].service_id)
    r = as_user("mona@test.edu").post(queue_url(data["affairs"], "complete"), follow_redirects=True)
    assert b"marked as completed" in r.data
    assert db.session.get(Ticket, t.ticket_id).status == TicketStatus.COMPLETED


def test_tc31_skip_serving_ticket_and_rejoin(as_user, data):
    t = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    queue_service.join_queue(data["s2"], data["affairs"].service_id)
    queue_service.call_next(data["mona"], data["affairs"].service_id)
    as_user("mona@test.edu").post(queue_url(data["affairs"], "skip"))
    assert db.session.get(Ticket, t.ticket_id).status == TicketStatus.SKIPPED
    again = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    assert again.daily_number == 3            # goes to the end of the queue


def test_tc32_unassigned_service_is_forbidden(as_user, data):
    c = as_user("karim@test.edu")
    assert c.get(queue_url(data["affairs"])).status_code == 403
    assert c.post(queue_url(data["affairs"], "next")).status_code == 403
    with pytest.raises(AccessDenied):
        queue_service.call_next(data["karim"], data["affairs"].service_id)


def test_tc33_cancelled_ticket_is_never_called(data):
    a = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    b = queue_service.join_queue(data["s2"], data["affairs"].service_id)
    queue_service.cancel_ticket(data["s1"], a.ticket_id)
    assert queue_service.call_next(data["mona"], data["affairs"].service_id).ticket_id == b.ticket_id


def test_tc34_status_json_changes_after_action(as_user, data):
    c = as_user("mona@test.edu")
    queue_service.join_queue(data["s1"], data["affairs"].service_id)
    before = c.get(queue_url(data["affairs"], "status")).get_json()
    c.post(queue_url(data["affairs"], "next"))
    after = c.get(queue_url(data["affairs"], "status")).get_json()
    assert before["waiting"] == ["001"] and after["serving"] == "001"
    assert before["version"] != after["version"]
