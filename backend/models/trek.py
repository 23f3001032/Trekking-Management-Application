from datetime import datetime
from extensions import db


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy | Moderate | Hard
    duration_days = db.Column(db.Integer, nullable=False)
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    status = db.Column(db.String(20), nullable=False, default="Pending")
    # Pending | Approved | Open | Closed | Started | Completed
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship("Booking", backref="trek", lazy=True)

    def booked_count(self):
        """Seats currently taken (active 'Booked' bookings)."""
        from models.booking import Booking
        return Booking.query.filter_by(trek_id=self.id, status="Booked").count()

    def set_capacity(self, total_slots):
        """Change the trek's capacity without ever going below the seats already booked.
        Available slots are always recalculated as capacity minus booked, so they can't drift."""
        total_slots = int(total_slots)
        booked = self.booked_count() if self.id else 0
        if total_slots < 1:
            raise ValueError("Total slots must be at least 1")
        if total_slots < booked:
            raise ValueError(f"Total slots can't be less than the {booked} seats already booked")
        self.total_slots = total_slots
        self.available_slots = total_slots - booked

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "difficulty": self.difficulty,
            "duration_days": self.duration_days,
            "total_slots": self.total_slots,
            "available_slots": self.available_slots,
            "assigned_staff_id": self.assigned_staff_id,
            "assigned_staff_name": self.assigned_staff.name if self.assigned_staff else None,
            "status": self.status,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "description": self.description,
        }
