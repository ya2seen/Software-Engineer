"""Modules 4 and 5 - Service management and staff / assignment management."""
import re

from sqlalchemy import func, select

from ..extensions import db
from ..models import Role, Service, Ticket, TicketStatus, User
from . import ValidationError
from .queue_service import today

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# --------------------------------------------------------------------------- services
def list_services():
    return db.session.execute(select(Service).order_by(Service.service_name)).scalars().all()


def _check_service_name(name: str, exclude_id=None) -> str:
    name = (name or "").strip()
    if not name:
        raise ValidationError("Service name is required.")
    if len(name) > 100:
        raise ValidationError("Service name must be 100 characters or fewer.")
    query = select(Service).where(func.lower(Service.service_name) == name.lower())
    if exclude_id is not None:
        query = query.where(Service.service_id != exclude_id)
    if db.session.execute(query).first():
        raise ValidationError(f"A service called \"{name}\" already exists.")
    return name


def create_service(name: str, description: str = "", is_open: bool = True) -> Service:
    """FR-24."""
    service = Service(service_name=_check_service_name(name),
                      description=(description or "").strip()[:255], is_open=bool(is_open))
    db.session.add(service)
    db.session.commit()
    return service


def update_service(service: Service, name: str, description: str, is_open: bool) -> Service:
    """FR-24 / FR-25."""
    service.service_name = _check_service_name(name, exclude_id=service.service_id)
    service.description = (description or "").strip()[:255]
    service.is_open = bool(is_open)
    db.session.commit()
    return service


def toggle_service(service: Service) -> Service:
    """FR-25: closing stops new tickets; tickets already in the queue can still be served."""
    service.is_open = not service.is_open
    db.session.commit()
    return service


# --------------------------------------------------------------------------- staff
def list_staff():
    return db.session.execute(
        select(User).where(User.role == Role.STAFF).order_by(User.name)).scalars().all()


def _services_from_ids(service_ids):
    ids = {int(i) for i in service_ids or []}
    if not ids:
        return []
    return db.session.execute(select(Service).where(Service.service_id.in_(ids))).scalars().all()


def _check_staff_fields(name, email, exclude_id=None):
    name = (name or "").strip()
    email = (email or "").strip().lower()
    if not name:
        raise ValidationError("Name is required.")
    if not EMAIL_RE.match(email):
        raise ValidationError("Enter a valid e-mail address.")
    query = select(User).where(User.email == email)
    if exclude_id is not None:
        query = query.where(User.user_id != exclude_id)
    if db.session.execute(query).first():
        raise ValidationError("Another account already uses this e-mail address.")
    return name, email


def _check_password(password):
    if len(password or "") < 8:
        raise ValidationError("Password must be at least 8 characters.")


def create_staff(name, email, password, service_ids) -> User:
    """FR-26 / FR-27: create a staff account and its service assignments."""
    name, email = _check_staff_fields(name, email)
    _check_password(password)
    staff = User(name=name, email=email, role=Role.STAFF, is_active=True)
    staff.set_password(password)
    staff.services = _services_from_ids(service_ids)
    db.session.add(staff)
    db.session.commit()
    return staff


def update_staff(staff: User, name, email, password, service_ids, is_active) -> User:
    """FR-26 / FR-27. An empty password keeps the current one."""
    name, email = _check_staff_fields(name, email, exclude_id=staff.user_id)
    if password:
        _check_password(password)
        staff.set_password(password)
    staff.name, staff.email, staff.is_active = name, email, bool(is_active)
    staff.services = _services_from_ids(service_ids)   # duplicates impossible: it is a set of rows
    db.session.commit()
    return staff


def toggle_staff_active(staff: User) -> User:
    staff.is_active = not staff.is_active
    db.session.commit()
    return staff


# --------------------------------------------------------------------------- dashboard
def dashboard_stats():
    def count(q):
        return db.session.scalar(q) or 0
    return {
        "services": count(select(func.count(Service.service_id))),
        "open_services": count(select(func.count(Service.service_id)).where(Service.is_open.is_(True))),
        "staff": count(select(func.count(User.user_id)).where(User.role == Role.STAFF)),
        "students": count(select(func.count(User.user_id)).where(User.role == Role.STUDENT)),
        "tickets_today": count(select(func.count(Ticket.ticket_id)).where(Ticket.queue_date == today())),
        "waiting_now": count(select(func.count(Ticket.ticket_id)).where(
            Ticket.queue_date == today(), Ticket.status == TicketStatus.WAITING)),
    }
