"""User routes -- register a new account and look one up by id."""
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models.user import User

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.post("")
def register_user():
    """Register a new user with full_name, email and password."""
    data = request.get_json(silent=True) or {}
    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")

    if not full_name or not email or not password:
        return (
            jsonify({"error": "full_name, email and password are required"}),
            400,
        )

    if User.query.filter_by(email=email).first() is not None:
        return jsonify({"error": "email already registered"}), 409

    user = User(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify(user.to_dict()), 201


@users_bp.get("/<int:user_id>")
def get_user(user_id):
    """Look up a user by id."""
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": f"User {user_id} not found"}), 404
    return jsonify(user.to_dict()), 200
