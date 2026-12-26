"""
CRUD for orders. This one's the most complex table since an order
is connected to a user, and connected to many products through the
order_items table.

Since we don't have real login sessions, the client just sends
user_id directly (same as the other routes) to say who the order
belongs to.
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.associations import order_items
from app.models.order import Order
from app.models.product import Product
from app.models.user import User

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")

ALLOWED_STATUSES = {"pending", "paid", "shipped", "completed", "cancelled"}


@orders_bp.get("")
def list_orders():
    """List all orders for one user. user_id comes from the URL (?user_id=)."""
    raw_user_id = request.args.get("user_id")
    if not raw_user_id:
        return jsonify({"error": "user_id query param is required"}), 400
    try:
        user_id = int(raw_user_id)
    except ValueError:
        return jsonify({"error": "user_id must be an integer"}), 400

    if db.session.get(User, user_id) is None:
        return jsonify({"error": f"User {user_id} not found"}), 404

    orders = Order.query.filter_by(user_id=user_id).all()
    return jsonify([o.to_dict() for o in orders]), 200


@orders_bp.get("/<int:order_id>")
def get_order(order_id):
    """Get one order, including the products inside it."""
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": f"Order {order_id} not found"}), 404

    rows = db.session.execute(
        db.select(
            order_items.c.order_item_id,
            order_items.c.product_id,
            order_items.c.quantity,
            order_items.c.unit_price,
        ).where(order_items.c.order_id == order_id)
    ).all()

    items = []
    for row in rows:
        product = db.session.get(Product, row.product_id)
        items.append(
            {
                "order_item_id": row.order_item_id,
                "product_id": row.product_id,
                "quantity": row.quantity,
                "unit_price": float(row.unit_price),
                "product": product.to_dict() if product else None,
            }
        )

    payload = order.to_dict()
    payload["items"] = items
    return jsonify(payload), 200


@orders_bp.post("")
def create_order():
    """
    Place a new order. Body needs user_id and a list of items, like:
    "items": [{"product_id": 1, "quantity": 2}, ...]

    We lock in the product's price right now (so if the price changes
    later, old orders don't change), and reduce stock_quantity.
    """
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    items = data.get("items")

    errors = []
    if not user_id:
        errors.append("user_id is required")
    elif db.session.get(User, user_id) is None:
        errors.append(f"User {user_id} not found")

    if not items or not isinstance(items, list):
        errors.append("items must be a non-empty list")
    else:
        for i, item in enumerate(items):
            if not isinstance(item, dict) or "product_id" not in item:
                errors.append(f"items[{i}] must include product_id")
                continue
            quantity = item.get("quantity", 1)
            try:
                quantity = int(quantity)
                if quantity <= 0:
                    errors.append(f"items[{i}].quantity must be > 0")
            except (TypeError, ValueError):
                errors.append(f"items[{i}].quantity must be an integer")

    if errors:
        return jsonify({"error": "validation failed", "details": errors}), 400

    # check that every product exists and has enough stock BEFORE we
    # start saving anything, so we don't end up with a half-created order
    resolved = []
    for item in items:
        product = db.session.get(Product, item["product_id"])
        if product is None:
            errors.append(f"Product {item['product_id']} not found")
            continue
        quantity = int(item.get("quantity", 1))
        if product.stock_quantity < quantity:
            errors.append(
                f"Product {product.product_id} has insufficient stock "
                f"({product.stock_quantity} available, {quantity} requested)"
            )
            continue
        resolved.append((product, quantity))

    if errors:
        return jsonify({"error": "validation failed", "details": errors}), 400

    total_amount = sum(product.price * quantity for product, quantity in resolved)

    order = Order(user_id=user_id, order_status="pending", total_amount=total_amount)
    db.session.add(order)
    db.session.flush()  # this gives us order.order_id early, before the final commit

    for product, quantity in resolved:
        db.session.execute(
            order_items.insert().values(
                order_id=order.order_id,
                product_id=product.product_id,
                quantity=quantity,
                unit_price=product.price,
            )
        )
        product.stock_quantity -= quantity

    db.session.commit()
    return jsonify(get_order(order.order_id)[0].get_json()), 201


@orders_bp.put("/<int:order_id>")
def update_order(order_id):
    """
    Update an order's status (pending/paid/shipped/completed/cancelled).
    We only let the status change here -- editing the items themselves
    would mean re-doing the stock math, so that's out of scope for now.
    """
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": f"Order {order_id} not found"}), 404

    data = request.get_json(silent=True) or {}
    order_status = data.get("order_status")

    if not order_status:
        return jsonify({"error": "order_status is required"}), 400
    if order_status not in ALLOWED_STATUSES:
        return (
            jsonify(
                {
                    "error": (
                        f"order_status must be one of {sorted(ALLOWED_STATUSES)}"
                    )
                }
            ),
            400,
        )

    order.order_status = order_status
    db.session.commit()
    return jsonify(order.to_dict()), 200


@orders_bp.delete("/<int:order_id>")
def delete_order(order_id):
    """Delete an order. The order_items get deleted automatically with it."""
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": f"Order {order_id} not found"}), 404

    db.session.delete(order)
    db.session.commit()
    return jsonify({"message": f"Order {order_id} deleted"}), 200
