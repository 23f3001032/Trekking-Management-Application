from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity
from extensions import db
from models import User
from utils.decorators import role_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    """Only Trekkers (Users) can self-register. Admin and Staff are created
    programmatically / by Admin respectively."""
    data = request.get_json(force=True) or {}
    required = ["name", "email", "password", "confirm_password"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    if data["password"] != data["confirm_password"]:
        return jsonify({"error": "Passwords do not match"}), 400

    if len(data["password"]) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    if User.query.filter_by(email=data["email"].lower().strip()).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(
        name=data["name"].strip(),
        email=data["email"].lower().strip(),
        contact_number=data.get("contact_number"),
        role="trekker",
        status="active",
    )
    user.set_password(data["password"])
    user.assign_member_code()
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registration successful. Please log in.", "user": user.to_dict()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(force=True) or {}
    email = (data.get("email") or "").lower().strip()
    password = data.get("password") or ""
    role = data.get("role")  # optional hint from the login screen (admin/staff/trekker)

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    if user.status == "blacklisted":
        return jsonify({"error": "Your account has been blacklisted. Contact Admin."}), 403

    if role and role != user.role:
        return jsonify({"error": f"This account is not registered as {role}"}), 403

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "name": user.name, "email": user.email},
    )
    return jsonify({"access_token": token, "user": user.to_dict()}), 200


# ---------- Own account (all roles): view profile, edit details, change password ----------


@auth_bp.get("/account")
@role_required("admin", "staff", "trekker")
def get_account():
    user = User.query.get_or_404(int(get_jwt_identity()))
    return jsonify(user.to_dict())


@auth_bp.put("/account")
@role_required("admin", "staff", "trekker")
def update_account():
    user = User.query.get_or_404(int(get_jwt_identity()))
    if user.status != "active":
        return jsonify({"error": "Your account is blacklisted"}), 403
    data = request.get_json(force=True) or {}

    if "name" in data:
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "Name cannot be empty"}), 400
        user.name = name
    if "contact_number" in data:
        contact = (data.get("contact_number") or "").strip()
        if contact and (not contact.isdigit() or not 7 <= len(contact) <= 15):
            return jsonify({"error": "Contact number must be 7 to 15 digits"}), 400
        user.contact_number = contact or None

    new_password = data.get("new_password") or ""
    if new_password:
        if not user.check_password(data.get("current_password") or ""):
            return jsonify({"error": "Current password is incorrect"}), 400
        if len(new_password) < 6:
            return jsonify({"error": "New password must be at least 6 characters"}), 400
        if new_password != (data.get("confirm_password") or ""):
            return jsonify({"error": "New passwords do not match"}), 400
        if user.check_password(new_password):
            return jsonify({"error": "New password must be different from the current one"}), 400
        user.set_password(new_password)

    db.session.commit()
    return jsonify(user.to_dict())
