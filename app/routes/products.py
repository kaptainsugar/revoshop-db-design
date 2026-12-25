"""
Real, database-backed Product CRUD (replaces the Checkpoint-2 hardcoded
demo routes). Mounted at /products.
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.category import Category
from app.models.order import Order
from app.models.product import Product

products_bp = Blueprint("products", __name__, url_prefix="/products")


def _validate_product_payload(data, *, partial=False):
    """
    Shared validation for create (partial=False) and update (partial=True).
    Returns (errors: list[str], cleaned: dict).
    """
    errors = []
    cleaned = {}

    def require(field):
        if field not in data or data.get(field) in (None, ""):
            errors.append(f"{field} is required")

    if not partial:
        for field in ("category_id", "product_name", "sku", "price"):
            require(field)

    if "category_id" in data and data.get("category_id") is not None:
        category_id = data.get("category_id")
        if Category.query.get(category_id) is None:
            errors.append(f"category_id {category_id} does not exist")
        else:
            cleaned["category_id"] = category_id

    if "product_name" in data and data.get("product_name") not in (None, ""):
        cleaned["product_name"] = data["product_name"]

    if "sku" in data and data.get("sku") not in (None, ""):
        cleaned["sku"] = data["sku"]

    if "price" in data and data.get("price") is not None:
        try:
            price = float(data["price"])
            if price < 0:
                errors.append("price must be >= 0")
            else:
                cleaned["price"] = price
        except (TypeError, ValueError):
            errors.append("price must be a number")

    if "stock_quantity" in data and data.get("stock_quantity") is not None:
        try:
            stock_quantity = int(data["stock_quantity"])
            if stock_quantity < 0:
                errors.append("stock_quantity must be >= 0")
            else:
                cleaned["stock_quantity"] = stock_quantity
        except (TypeError, ValueError):
            errors.append("stock_quantity must be an integer")

    return errors, cleaned


@products_bp.get("")
def list_products():
    """GET /products -> all products as JSON."""
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products]), 200


@products_bp.get("/<int:product_id>")
def get_product(product_id):
    """GET /products/<id> -> matching product, or 404 JSON."""
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": f"Product {product_id} not found"}), 404
    return jsonify(product.to_dict()), 200


@products_bp.post("")
def create_product():
    """
    POST /products
    Body (JSON): { category_id, product_name, sku, price, stock_quantity? }
    """
    data = request.get_json(silent=True) or {}
    errors, cleaned = _validate_product_payload(data, partial=False)
    if errors:
        return jsonify({"error": "validation failed", "details": errors}), 400

    if Product.query.filter_by(sku=cleaned["sku"]).first() is not None:
        return jsonify({"error": f"sku '{cleaned['sku']}' already exists"}), 409

    product = Product(
        category_id=cleaned["category_id"],
        product_name=cleaned["product_name"],
        sku=cleaned["sku"],
        price=cleaned["price"],
        stock_quantity=cleaned.get("stock_quantity", 0),
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201


@products_bp.put("/<int:product_id>")
def update_product(product_id):
    """PUT /products/<id> -> update any subset of fields."""
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": f"Product {product_id} not found"}), 404

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "request body cannot be empty"}), 400

    errors, cleaned = _validate_product_payload(data, partial=True)

    if "sku" in cleaned:
        existing = Product.query.filter_by(sku=cleaned["sku"]).first()
        if existing is not None and existing.product_id != product_id:
            errors.append(f"sku '{cleaned['sku']}' already exists")

    if errors:
        return jsonify({"error": "validation failed", "details": errors}), 400

    for field, value in cleaned.items():
        setattr(product, field, value)

    db.session.commit()
    return jsonify(product.to_dict()), 200


@products_bp.delete("/<int:product_id>")
def delete_product(product_id):
    """
    DELETE /products/<id>
    Blocked (409) if the product is referenced by any order whose
    status isn't cancelled -- i.e. it still has "active" orders.
    """
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": f"Product {product_id} not found"}), 404

    has_active_orders = (
        Order.query.filter(Order.products.any(Product.product_id == product_id))
        .filter(Order.order_status != "cancelled")
        .first()
        is not None
    )
    if has_active_orders:
        return (
            jsonify(
                {
                    "error": (
                        f"Product {product_id} has active orders and cannot "
                        "be deleted"
                    )
                }
            ),
            409,
        )

    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": f"Product {product_id} deleted"}), 200
