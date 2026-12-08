from datetime import date, datetime

from sqlalchemy import Index, UniqueConstraint, text

from ..extensions import db


class TicketStatus:
    """Ticket states from SRS Section 3.2."""
    WAITING = "Waiting"
    SERVING = "Serving"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
    SKIPPED = "Skipped"
    ACTIVE = (WAITING, SERVING)


class Ticket(db.Model):
    __tablename__ = "tickets"

    ticket_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey("services.service_id"), nullable=False)
    daily_number = db.Column(db.Integer, nullable=False)
    queue_date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(10), nullable=False, default=TicketStatus.WAITING)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    student = db.relationship("User", back_populates="tickets")
    service = db.relationship("Service", back_populates="tickets")

    # The business rules are enforced by the database itself, so two simultaneous
    # requests can never break them (NFR-06):
    __table_args__ = (
        # FR-08 / BR-2: numbers are unique per service and day.
        UniqueConstraint("service_id", "queue_date", "daily_number", name="uq_ticket_daily_number"),
        # FR-09 / BR-1: a student can hold only one active (Waiting/Serving) ticket.
        Index("uq_one_active_ticket_per_student", "student_id", unique=True,
              sqlite_where=text("status IN ('Waiting', 'Serving')")),
        # FR-19 / BR-3: a service can have only one Serving ticket.
        Index("uq_one_serving_ticket_per_service", "service_id", unique=True,
              sqlite_where=text("status = 'Serving'")),
    )

    @property
    def display_number(self) -> str:
        return f"{self.daily_number:03d}"

    @property
    def is_active(self) -> bool:
        return self.status in TicketStatus.ACTIVE

    def __repr__(self):
        return f"<Ticket {self.display_number} {self.status}>"
