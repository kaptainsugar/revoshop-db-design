"""
Warm-up routes: hardcoded product data, NO database involved yet.

Satisfies: "A minimal Flask app with hardcoded product routes
(warm-up, no DB yet)." Keys mirror the real `products` table naming
(product_id, product_name, price) for consistency with the rest of the app.
"""
from flask import Blueprint, jsonify

products_demo_bp = Blueprint("products_demo", __name__, url_prefix="/products")

# Hardcoded list of dictionaries, same catalog as seed.sql, so the demo
# data and the real seeded data agree with each other.
HARDCODED_PRODUCTS = [
    {"product_id": 1, "product_name": "Wireless Mechanical Keyboard", "price": 750000},
    {"product_id": 2, "product_name": "USB-C Multiport Hub", "price": 320000},
    {"product_id": 3, "product_name": "Heavyweight Cotton Hoodie", "price": 285000},
    {"product_id": 4, "product_name": "Everyday Chino Shorts", "price": 195000},
    {"product_id": 5, "product_name": "Insulated Stainless Tumbler", "price": 165000},
    {"product_id": 6, "product_name": "Non-Slip Yoga Mat", "price": 210000},
]


@products_demo_bp.get("")
def list_products():
    """GET /products -> full hardcoded list as JSON."""
    return jsonify(HARDCODED_PRODUCTS), 200


@products_demo_bp.get("/<int:product_id>")
def get_product(product_id):
    """GET /products/<id> -> matching hardcoded product, or 404 JSON."""
    product = next(
        (p for p in HARDCODED_PRODUCTS if p["product_id"] == product_id), None
    )
    if product is None:
        return jsonify({"error": f"Product {product_id} not found"}), 404
    return jsonify(product), 200
