from datetime import datetime
from extensions import db


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default="Booked")  # Booked | Cancelled | Completed
    payment_status = db.Column(db.String(20), default="N/A")
    # Note: duplicate-booking prevention (no 2 active "Booked" rows for same
    # user+trek) is enforced in application logic, not a DB constraint,
    # so a cancelled booking doesn't block re-booking the same trek.

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.name if self.user else None,
            "user_email": self.user.email if self.user else None,
            "trek_id": self.trek_id,
            "trek_name": self.trek.name if self.trek else None,
            "location": self.trek.location if self.trek else None,
            "booking_date": self.booking_date.isoformat() if self.booking_date else None,
            "status": self.status,
            "payment_status": self.payment_status,
            "start_date": self.trek.start_date.isoformat() if self.trek and self.trek.start_date else None,
            "end_date": self.trek.end_date.isoformat() if self.trek and self.trek.end_date else None,
        }
