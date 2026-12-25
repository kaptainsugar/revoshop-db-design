"""
Auth routes.

Module 2 doesn't require session/token auth (JWT is optional/exploratory
only) -- this just checks email+password against the stored hash and
returns the user. Downstream endpoints (orders) take user_id directly in
the request body/params instead of a real auth token, per the brief.
"""
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from app.models.user import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/login")
def login():
    """
    POST /auth/login
    Body (JSON): { "email": str, "password": str }
    Returns the user (no password) on success, 401 on bad credentials.
    """
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "invalid email or password"}), 401

    return jsonify(user.to_dict()), 200
