from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


# Per-role display IDs: the first trekker is U001, the first staff member TS001.
# The primary key `id` stays shared across roles (unified user model).
MEMBER_CODE_PREFIX = {"admin": "ADM", "staff": "TS", "trekker": "U"}


class User(db.Model):
    """Unified user model for Admin, Trek Staff, and Trekkers (User)."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    contact_number = db.Column(db.String(20))
    role = db.Column(db.String(20), nullable=False, default="trekker")  # admin | staff | trekker
    status = db.Column(db.String(20), nullable=False, default="active")  # active | blacklisted
    member_code = db.Column(db.String(12), unique=True, index=True)  # e.g. U001, TS001
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Staff-only extra fields
    experience_years = db.Column(db.Integer)
    specialization = db.Column(db.String(120))

    bookings = db.relationship("Booking", backref="user", lazy=True, foreign_keys="Booking.user_id")
    assigned_treks = db.relationship("Trek", backref="assigned_staff", lazy=True, foreign_keys="Trek.assigned_staff_id")

    @staticmethod
    def next_member_code(role):
        """Next free code for this role. Codes are never reused, even after a delete."""
        prefix = MEMBER_CODE_PREFIX.get(role, "U")
        with db.session.no_autoflush:
            codes = [c for (c,) in db.session.query(User.member_code)
                     .filter(User.member_code.like(f"{prefix}%")).all() if c]
        numbers = [int(c[len(prefix):]) for c in codes if c[len(prefix):].isdigit()]
        return f"{prefix}{(max(numbers) + 1 if numbers else 1):03d}"

    def assign_member_code(self):
        if not self.member_code:
            self.member_code = User.next_member_code(self.role)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "contact_number": self.contact_number,
            "member_code": self.member_code,
            "role": self.role,
            "status": self.status,
            "experience_years": self.experience_years,
            "specialization": self.specialization,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
