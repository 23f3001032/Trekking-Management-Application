from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity


def role_required(*roles):
    """Restrict an endpoint to one or more roles: 'admin', 'staff', 'trekker'.

    Besides the role in the token, it also checks the account in the database on
    every request, so a user or staff member who is blacklisted while logged in is
    blocked straight away instead of when their token expires."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in roles:
                return jsonify({"error": "Forbidden: insufficient role"}), 403

            from models import User  # local import avoids a circular import at startup
            user = User.query.get(int(get_jwt_identity()))
            if user is None:
                return jsonify({"error": "Account not found"}), 401
            if user.status != "active":
                return jsonify({"error": "Your account has been blacklisted. Contact the admin."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
