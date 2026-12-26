"""
Login route.

We're not doing real session/token login yet (that's an extra topic,
not required this module), so this just checks the email + password
against the hashed password in the DB and sends back the user if it
matches. Other routes (like orders) just take user_id directly instead
of reading it from a login session.
"""
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from app.models.user import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/login")
def login():
    """Check email + password, return the user if it's correct."""
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "invalid email or password"}), 401

    return jsonify(user.to_dict()), 200
