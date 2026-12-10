from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import db, cache
from models import Trek, Booking, User
from utils.decorators import role_required

staff_bp = Blueprint("staff", __name__, url_prefix="/api/staff")


@staff_bp.get("/dashboard")
@role_required("staff")
def dashboard():
    staff_id = int(get_jwt_identity())
    treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
    total_participants = 0
    ongoing = 0
    trek_rows = []
    for t in treks:
        count = Booking.query.filter_by(trek_id=t.id).filter(Booking.status != "Cancelled").count()
        total_participants += count
        if t.status in ("Open", "Started"):
            ongoing += 1
        row = t.to_dict()
        row["participant_count"] = count
        trek_rows.append(row)
    return jsonify({
        "assigned_treks": len(treks),
        "total_participants": total_participants,
        "ongoing_treks": ongoing,
        "treks": trek_rows,
    })


def _own_trek_or_404(trek_id, staff_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != staff_id:
        return None
    return trek


@staff_bp.get("/treks")
@role_required("staff")
def my_treks():
    staff_id = int(get_jwt_identity())
    treks = Trek.query.filter_by(assigned_staff_id=staff_id).order_by(Trek.id.desc()).all()
    return jsonify([t.to_dict() for t in treks])


@staff_bp.put("/treks/<int:trek_id>")
@role_required("staff")
def update_trek(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _own_trek_or_404(trek_id, staff_id)
    if trek is None:
        return jsonify({"error": "You are not assigned to this trek"}), 403

    data = request.get_json(force=True) or {}
    if trek.status == "Completed":
        return jsonify({"error": "A completed trek can't be changed"}), 400
    if "total_slots" in data:
        # Staff change the trek's capacity; available slots are recalculated from real
        # bookings, so capacity can never drop below seats already booked (no overbooking).
        try:
            trek.set_capacity(data["total_slots"])
        except (TypeError, ValueError) as err:
            message = str(err) if "slots" in str(err) else "Total slots must be a whole number"
            return jsonify({"error": message}), 400
    if "status" in data:
        if data["status"] not in ("Pending", "Approved", "Open", "Closed", "Started", "Completed"):
            return jsonify({"error": "Invalid status"}), 400
        trek.status = data["status"]

    db.session.commit()
    try:
        cache.clear()
    except Exception:
        pass
    return jsonify(trek.to_dict())


@staff_bp.put("/treks/<int:trek_id>/start")
@role_required("staff")
def mark_started(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _own_trek_or_404(trek_id, staff_id)
    if trek is None:
        return jsonify({"error": "You are not assigned to this trek"}), 403
    if trek.status in ("Started", "Completed"):
        return jsonify({"error": f"Trek is already {trek.status.lower()}"}), 400

    # Once a trek has started, no new bookings are accepted (booking needs "Open").
    trek.status = "Started"
    db.session.commit()
    try:
        cache.clear()
    except Exception:
        pass
    return jsonify(trek.to_dict())


@staff_bp.put("/treks/<int:trek_id>/complete")
@role_required("staff")
def mark_completed(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _own_trek_or_404(trek_id, staff_id)
    if trek is None:
        return jsonify({"error": "You are not assigned to this trek"}), 403

    trek.status = "Completed"
    db.session.commit()

    # Mark all active bookings for this trek as Completed too
    bookings = Booking.query.filter_by(trek_id=trek.id).filter(Booking.status == "Booked").all()
    for b in bookings:
        b.status = "Completed"
    db.session.commit()
    try:
        cache.clear()
    except Exception:
        pass
    return jsonify(trek.to_dict())


@staff_bp.get("/treks/<int:trek_id>/participants")
@role_required("staff")
def participants(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _own_trek_or_404(trek_id, staff_id)
    if trek is None:
        return jsonify({"error": "You are not assigned to this trek"}), 403

    bookings = Booking.query.filter_by(trek_id=trek.id).filter(Booking.status != "Cancelled").all()
    return jsonify([b.to_dict() for b in bookings])


@staff_bp.put("/treks/<int:trek_id>/participants/<int:booking_id>/remove")
@role_required("staff")
def remove_participant(trek_id, booking_id):
    """Staff manage their participant list: remove a trekker (e.g. no-show or unfit to trek).
    The booking is marked Cancelled (kept in history) and the seat is freed."""
    staff_id = int(get_jwt_identity())
    trek = _own_trek_or_404(trek_id, staff_id)
    if trek is None:
        return jsonify({"error": "You are not assigned to this trek"}), 403
    booking = Booking.query.filter_by(id=booking_id, trek_id=trek.id).first_or_404()
    if booking.status != "Booked":
        return jsonify({"error": "Only active participants can be removed"}), 400

    booking.status = "Cancelled"
    db.session.flush()  # so booked_count() below no longer includes this booking
    trek.available_slots = trek.total_slots - trek.booked_count()
    db.session.commit()
    try:
        cache.clear()
    except Exception:
        pass
    return jsonify(booking.to_dict())
