"""
CRUD for categories. Pretty much the simplest table in the app since
categories don't depend on anything else -- products depend on them.
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.category import Category

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


@categories_bp.get("")
def list_categories():
    """Return every category."""
    categories = Category.query.all()
    return jsonify([c.to_dict() for c in categories]), 200


@categories_bp.get("/<int:category_id>")
def get_category(category_id):
    """Return one category, plus the products inside it."""
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category {category_id} not found"}), 404

    payload = category.to_dict()
    payload["products"] = [p.to_dict() for p in category.products]
    return jsonify(payload), 200


@categories_bp.post("")
def create_category():
    """Create a category. Needs category_name, description is optional."""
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
    """Update a category's name and/or description."""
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
    """Delete a category -- but not if it still has products in it."""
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
