from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db


class Role:
    """The three user classes from SRS Section 3."""
    STUDENT = "Student"
    STAFF = "Staff"
    ADMIN = "Admin"
    ALL = (STUDENT, STAFF, ADMIN)


# Many-to-many link between staff users and services (table STAFF_SERVICE).
# The composite primary key prevents duplicate assignments.
staff_service = db.Table(
    "staff_service",
    db.Column("staff_id", db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"),
              primary_key=True),
    db.Column("service_id", db.Integer, db.ForeignKey("services.service_id", ondelete="CASCADE"),
              primary_key=True),
)


class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    services = db.relationship("Service", secondary=staff_service, back_populates="staff",
                               order_by="Service.service_name")
    tickets = db.relationship("Ticket", back_populates="student")

    # NFR-03: only a salted hash is stored, never the plain password.
    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_assigned_to(self, service) -> bool:
        return self.role == Role.STAFF and service in self.services

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
