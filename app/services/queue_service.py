"""Modules 2 and 3 - Student ticket operations and staff queue operations."""
from datetime import date

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Role, Service, Ticket, TicketStatus, User
from . import AccessDenied, QueueError


def today() -> date:
    return date.today()


# --------------------------------------------------------------------------- daily rule
def close_previous_days() -> int:
    """BR-8: tickets still active from an earlier day are closed as Skipped.

    Called once per request, so a new queue day always starts clean.
    """
    result = db.session.execute(
        update(Ticket)
        .where(Ticket.status.in_(TicketStatus.ACTIVE), Ticket.queue_date < today())
        .values(status=TicketStatus.SKIPPED)
    )
    if result.rowcount:
        db.session.commit()
    return result.rowcount


# --------------------------------------------------------------------------- queries
def waiting_count(service_id: int) -> int:
    return db.session.scalar(
        select(func.count(Ticket.ticket_id)).where(
            Ticket.service_id == service_id,
            Ticket.queue_date == today(),
            Ticket.status == TicketStatus.WAITING,
        )
    )


def serving_ticket(service_id: int):
    return db.session.execute(
        select(Ticket).where(Ticket.service_id == service_id, Ticket.status == TicketStatus.SERVING)
    ).scalar_one_or_none()


def waiting_tickets(service_id: int):
    """Waiting tickets in queue order: creation time, then id (FR-17)."""
    return db.session.execute(
        select(Ticket)
        .where(Ticket.service_id == service_id, Ticket.queue_date == today(),
               Ticket.status == TicketStatus.WAITING)
        .order_by(Ticket.created_at, Ticket.ticket_id)
    ).scalars().all()


def open_services_with_counts():
    """FR-06: open services with their number of Waiting tickets."""
    services = db.session.execute(
        select(Service).where(Service.is_open.is_(True)).order_by(Service.service_name)
    ).scalars().all()
    return [(s, waiting_count(s.service_id)) for s in services]


def active_ticket_for(student: User):
    return db.session.execute(
        select(Ticket).where(Ticket.student_id == student.user_id,
                             Ticket.status.in_(TicketStatus.ACTIVE))
    ).scalar_one_or_none()


def latest_ticket_today(student: User):
    return db.session.execute(
        select(Ticket).where(Ticket.student_id == student.user_id, Ticket.queue_date == today())
        .order_by(Ticket.created_at.desc(), Ticket.ticket_id.desc()).limit(1)
    ).scalar_one_or_none()


def tickets_ahead(ticket: Ticket) -> int:
    """FR-13: count Waiting tickets created earlier, never subtract ticket numbers."""
    if ticket.status != TicketStatus.WAITING:
        return 0
    return db.session.scalar(
        select(func.count(Ticket.ticket_id)).where(
            Ticket.service_id == ticket.service_id,
            Ticket.queue_date == ticket.queue_date,
            Ticket.status == TicketStatus.WAITING,
            or_(Ticket.created_at < ticket.created_at,
                and_(Ticket.created_at == ticket.created_at, Ticket.ticket_id < ticket.ticket_id)),
        )
    )


def ticket_status(ticket):
    """FR-12 / FR-14: everything the My Ticket page shows (also served as JSON)."""
    if ticket is None:
        return {"has_ticket": False, "version": "none"}
    serving = serving_ticket(ticket.service_id)
    ahead = tickets_ahead(ticket)
    serving_number = serving.display_number if serving else None
    return {
        "has_ticket": True,
        "ticket_id": ticket.ticket_id,
        "number": ticket.display_number,
        "service": ticket.service.service_name,
        "status": ticket.status,
        "serving_number": serving_number,
        "ahead": ahead,
        "your_turn": ticket.status == TicketStatus.SERVING,
        "version": f"{ticket.ticket_id}|{ticket.status}|{serving_number}|{ahead}",
    }


# --------------------------------------------------------------------------- student actions
def join_queue(student: User, service_id: int) -> Ticket:
    """UC-02: create the next ticket for today (FR-07 .. FR-10)."""
    service = db.session.get(Service, service_id)
    if service is None:
        raise QueueError("That service does not exist.", "danger")
    if not service.is_open:
        raise QueueError(f"{service.service_name} is closed for new tickets right now.")
    if active_ticket_for(student):
        raise QueueError("You already have an active ticket. Cancel it or wait until it is served "
                         "before joining another queue.")

    # The next number is max+1. If two students press Join at the same moment, the
    # UNIQUE(service_id, queue_date, daily_number) constraint rejects one insert and
    # we simply try again with the following number.
    for _ in range(5):
        last = db.session.scalar(
            select(func.max(Ticket.daily_number)).where(
                Ticket.service_id == service_id, Ticket.queue_date == today())
        ) or 0
        ticket = Ticket(student_id=student.user_id, service_id=service_id,
                        daily_number=last + 1, queue_date=today(), status=TicketStatus.WAITING)
        db.session.add(ticket)
        try:
            db.session.commit()
            return ticket
        except IntegrityError:
            db.session.rollback()
            if active_ticket_for(student):   # the same student double-clicked
                raise QueueError("You already have an active ticket.")
    raise QueueError("The queue is busy. Please try again.", "danger")


def cancel_ticket(student: User, ticket_id: int) -> Ticket:
    """UC-04 / FR-15: only the owner can cancel, and only while Waiting."""
    ticket = db.session.get(Ticket, ticket_id)
    if ticket is None or ticket.student_id != student.user_id:
        raise QueueError("Ticket not found.", "danger")
    # Conditional update: if staff called the ticket a moment ago, nothing changes.
    result = db.session.execute(
        update(Ticket)
        .where(Ticket.ticket_id == ticket_id, Ticket.status == TicketStatus.WAITING)
        .values(status=TicketStatus.CANCELLED)
    )
    db.session.commit()
    if result.rowcount == 0:
        raise QueueError("This ticket can no longer be cancelled because it is not Waiting.")
    db.session.refresh(ticket)
    return ticket


# --------------------------------------------------------------------------- staff actions
def require_assignment(staff: User, service_id: int) -> Service:
    """FR-23: staff may operate only services assigned to them."""
    service = db.session.get(Service, service_id)
    if service is None or staff.role != Role.STAFF or not staff.is_assigned_to(service):
        raise AccessDenied("You are not assigned to this service.")
    return service


def queue_snapshot(service: Service):
    """FR-17: Serving ticket, ordered Waiting list and today's totals."""
    serving = serving_ticket(service.service_id)
    waiting = waiting_tickets(service.service_id)
    counts = dict(db.session.execute(
        select(Ticket.status, func.count(Ticket.ticket_id))
        .where(Ticket.service_id == service.service_id, Ticket.queue_date == today())
        .group_by(Ticket.status)
    ).all())
    version = f"{serving.ticket_id if serving else '-'}|{','.join(str(t.ticket_id) for t in waiting)}"
    return {"service": service, "serving": serving, "waiting": waiting,
            "completed": counts.get(TicketStatus.COMPLETED, 0),
            "skipped": counts.get(TicketStatus.SKIPPED, 0),
            "cancelled": counts.get(TicketStatus.CANCELLED, 0),
            "version": version}


def call_next(staff: User, service_id: int) -> Ticket:
    """UC-05: move the oldest Waiting ticket to Serving (FR-18 .. FR-20)."""
    require_assignment(staff, service_id)
    current = serving_ticket(service_id)
    if current:
        raise QueueError(f"Ticket {current.display_number} is still being served. "
                         "Complete or skip it first.")
    for _ in range(5):
        waiting = waiting_tickets(service_id)
        if not waiting:
            raise QueueError("The queue is empty. There is no Waiting ticket to call.", "info")
        oldest = waiting[0]
        try:
            result = db.session.execute(
                update(Ticket)
                .where(Ticket.ticket_id == oldest.ticket_id, Ticket.status == TicketStatus.WAITING)
                .values(status=TicketStatus.SERVING)
            )
            db.session.commit()
        except IntegrityError:   # another staff member called a ticket at the same moment
            db.session.rollback()
            raise QueueError("Another ticket was just called for this service. Refresh the page.")
        if result.rowcount == 1:
            db.session.refresh(oldest)
            return oldest
        # The student cancelled in the meantime: try the next ticket.
    raise QueueError("The queue is busy. Please try again.", "danger")


def finish_ticket(staff: User, service_id: int, outcome: str) -> Ticket:
    """UC-06 / UC-07: mark the Serving ticket Completed or Skipped (FR-21, FR-22)."""
    if outcome not in (TicketStatus.COMPLETED, TicketStatus.SKIPPED):
        raise ValueError(outcome)
    require_assignment(staff, service_id)
    ticket = serving_ticket(service_id)
    if ticket is None:
        raise QueueError("No ticket is being served right now.", "info")
    db.session.execute(
        update(Ticket)
        .where(Ticket.ticket_id == ticket.ticket_id, Ticket.status == TicketStatus.SERVING)
        .values(status=outcome)
    )
    db.session.commit()
    db.session.refresh(ticket)
    return ticket
