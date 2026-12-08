from ..extensions import db
from .user import staff_service


class Service(db.Model):
    __tablename__ = "services"

    service_id = db.Column(db.Integer, primary_key=True)
    service_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=False, default="")
    is_open = db.Column(db.Boolean, nullable=False, default=True)

    staff = db.relationship("User", secondary=staff_service, back_populates="services")
    tickets = db.relationship("Ticket", back_populates="service")

    def __repr__(self):
        return f"<Service {self.service_name}>"
