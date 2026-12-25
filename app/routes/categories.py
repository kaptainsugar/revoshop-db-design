"""
Category CRUD. Mounted at /categories.
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.category import Category

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


@categories_bp.get("")
def list_categories():
    """GET /categories -> all categories as JSON."""
    categories = Category.query.all()
    return jsonify([c.to_dict() for c in categories]), 200


@categories_bp.get("/<int:category_id>")
def get_category(category_id):
    """GET /categories/<id> -> category + its products, or 404 JSON."""
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category {category_id} not found"}), 404

    payload = category.to_dict()
    payload["products"] = [p.to_dict() for p in category.products]
    return jsonify(payload), 200


@categories_bp.post("")
def create_category():
    """
    POST /categories
    Body (JSON): { "category_name": str, "description"?: str }
    """
    data = request.get_json(silent=True) or {}
    category_name = data.get("category_name")
    description = data.get("description")

    if not category_name:
        return jsonify({"error": "category_name is required"}), 400

    if Category.query.filter_by(category_name=category_name).first() is not None:
        return (
            jsonify({"error": f"category_name '{category_name}' already exists"}),
            409,
        )

    category = Category(category_name=category_name, description=description)
    db.session.add(category)
    db.session.commit()
    return jsonify(category.to_dict()), 201


@categories_bp.put("/<int:category_id>")
def update_category(category_id):
    """PUT /categories/<id> -> update category_name and/or description."""
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category {category_id} not found"}), 404

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "request body cannot be empty"}), 400

    category_name = data.get("category_name")
    if category_name is not None:
        if category_name == "":
            return jsonify({"error": "category_name cannot be empty"}), 400
        existing = Category.query.filter_by(category_name=category_name).first()
        if existing is not None and existing.category_id != category_id:
            return (
                jsonify(
                    {"error": f"category_name '{category_name}' already exists"}
                ),
                409,
            )
        category.category_name = category_name

    if "description" in data:
        category.description = data["description"]

    db.session.commit()
    return jsonify(category.to_dict()), 200


@categories_bp.delete("/<int:category_id>")
def delete_category(category_id):
    """
    DELETE /categories/<id>
    Blocked (409) if the category still has products attached to it.
    """
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category {category_id} not found"}), 404

    if category.products:
        return (
            jsonify(
                {
                    "error": (
                        f"Category {category_id} still has products attached "
                        "and cannot be deleted"
                    )
                }
            ),
            409,
        )

    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": f"Category {category_id} deleted"}), 200
