"""
This was my very first version of the product routes, from before I
had a database connected -- just a hardcoded Python list standing in
for real data. Kept here as a reminder of where this started.
Not used anymore, see products.py for the real version.
"""
from flask import Blueprint, jsonify

products_demo_bp = Blueprint("products_demo", __name__, url_prefix="/products")

# same products as seed.sql, just typed out here directly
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
    """Return the hardcoded list."""
    return jsonify(HARDCODED_PRODUCTS), 200


@products_demo_bp.get("/<int:product_id>")
def get_product(product_id):
    """Find one product in the hardcoded list by id."""
    product = next(
        (p for p in HARDCODED_PRODUCTS if p["product_id"] == product_id), None
    )
    if product is None:
        return jsonify({"error": f"Product {product_id} not found"}), 404
    return jsonify(product), 200
