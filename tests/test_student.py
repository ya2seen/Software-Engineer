"""Module 2 - Student: join, view and cancel tickets (FR-06 .. FR-16)."""
from datetime import date, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Ticket, TicketStatus
from app.services import QueueError, queue_service


def join(client, service):
    return client.post(f"/student/join/{service.service_id}", follow_redirects=True)


def test_tc11_only_open_services_are_listed(as_user, data):
    r = as_user("s1@test.edu").get("/student/services")
    assert b"Student Affairs" in r.data and b"Finance Office" in r.data
    assert b"IT Help Desk" not in r.data


def test_tc12_join_creates_ticket_001(as_user, data):
    r = join(as_user("s1@test.edu"), data["affairs"])
    assert b"Ticket 001 created for Student Affairs" in r.data
    t = Ticket.query.one()
    assert (t.daily_number, t.status, t.queue_date) == (1, TicketStatus.WAITING, date.today())


def test_tc13_numbers_are_sequential_per_service(as_user, data):
    join(as_user("s1@test.edu"), data["affairs"])
    join(as_user("s2@test.edu"), data["affairs"])
    join(as_user("s3@test.edu"), data["finance"])
    numbers = {(t.service.service_name, t.daily_number) for t in Ticket.query.all()}
    assert numbers == {("Student Affairs", 1), ("Student Affairs", 2), ("Finance Office", 1)}


def test_tc14_numbering_restarts_on_a_new_day(data):
    yesterday = date.today() - timedelta(days=1)
    db.session.add(Ticket(student_id=data["s2"].user_id, service_id=data["affairs"].service_id,
                          daily_number=57, queue_date=yesterday, status=TicketStatus.COMPLETED))
    db.session.commit()
    t = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    assert t.daily_number == 1


def test_tc15_closed_service_is_rejected(as_user, data):
    r = join(as_user("s1@test.edu"), data["it"])
    assert b"is closed for new tickets" in r.data
    assert Ticket.query.count() == 0


def test_tc16_second_active_ticket_is_rejected(as_user, data):
    c = as_user("s1@test.edu")
    join(c, data["affairs"])
    r = join(c, data["finance"])
    assert b"You already have an active ticket" in r.data
    assert Ticket.query.count() == 1


def test_tc17_ticket_page_shows_position(as_user, data):
    join(as_user("s1@test.edu"), data["affairs"])
    join(as_user("s2@test.edu"), data["affairs"])
    info = as_user("s2@test.edu").get("/student/ticket/status").get_json()
    assert info["number"] == "002" and info["ahead"] == 1 and info["status"] == "Waiting"


def test_tc18_ahead_counts_records_not_number_difference(data):
    a = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    queue_service.join_queue(data["s2"], data["affairs"].service_id)
    c = queue_service.join_queue(data["s3"], data["affairs"].service_id)
    queue_service.cancel_ticket(data["s1"], a.ticket_id)
    assert c.daily_number - 1 == 2           # naive subtraction would say 2
    assert queue_service.tickets_ahead(c) == 1  # only ticket 002 is really ahead


def test_tc19_your_turn_is_shown_when_called(as_user, data):
    join(as_user("s1@test.edu"), data["affairs"])
    queue_service.call_next(data["mona"], data["affairs"].service_id)
    r = as_user("s1@test.edu").get("/student/ticket")
    assert b"It is your turn!" in r.data


def test_tc20_cancel_waiting_ticket(as_user, data):
    c = as_user("s1@test.edu")
    join(c, data["affairs"])
    t = Ticket.query.one()
    r = c.post(f"/student/ticket/{t.ticket_id}/cancel", follow_redirects=True)
    assert b"was cancelled" in r.data
    assert db.session.get(Ticket, t.ticket_id).status == TicketStatus.CANCELLED


def test_tc21_cannot_cancel_serving_ticket(data):
    t = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    queue_service.call_next(data["mona"], data["affairs"].service_id)
    with pytest.raises(QueueError, match="not Waiting"):
        queue_service.cancel_ticket(data["s1"], t.ticket_id)


def test_tc22_cannot_cancel_someone_elses_ticket(data):
    t = queue_service.join_queue(data["s1"], data["affairs"].service_id)
    with pytest.raises(QueueError, match="not found"):
        queue_service.cancel_ticket(data["s2"], t.ticket_id)


def test_tc23_database_blocks_two_active_tickets(data):
    """NFR-06: even a direct insert cannot break the one-active-ticket rule."""
    queue_service.join_queue(data["s1"], data["affairs"].service_id)
    db.session.add(Ticket(student_id=data["s1"].user_id, service_id=data["finance"].service_id,
                          daily_number=1, queue_date=date.today(), status=TicketStatus.WAITING))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_tc24_database_blocks_duplicate_daily_number(data):
    queue_service.join_queue(data["s1"], data["affairs"].service_id)
    db.session.add(Ticket(student_id=data["s2"].user_id, service_id=data["affairs"].service_id,
                          daily_number=1, queue_date=date.today(), status=TicketStatus.WAITING))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_tc25_yesterdays_active_tickets_are_closed(data):
    old = Ticket(student_id=data["s1"].user_id, service_id=data["affairs"].service_id,
                 daily_number=4, queue_date=date.today() - timedelta(days=1),
                 status=TicketStatus.WAITING, created_at=datetime.now() - timedelta(days=1))
    db.session.add(old)
    db.session.commit()
    assert queue_service.close_previous_days() == 1
    assert db.session.get(Ticket, old.ticket_id).status == TicketStatus.SKIPPED
    # ... so the student can join today
    assert queue_service.join_queue(data["s1"], data["affairs"].service_id).daily_number == 1
