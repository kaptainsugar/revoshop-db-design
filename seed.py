"""
Python/SQLAlchemy seed script for the Flask layer (Checkpoint 2).

This mirrors seed.sql from Checkpoint 1 (same catalog, same users), with
the mentor-feedback fixes already applied:
  - Chino Shorts unit_price in order_items matches products.price (195000).
  - ordered_at values are staggered across different days.

Run with:
    python seed.py
"""
from datetime import datetime, timedelta, timezone

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Category, Product, User, Order
from app.models.associations import order_items

app = create_app()

with app.app_context():
    # --- Clean slate -------------------------------------------------
    db.session.execute(order_items.delete())
    Order.query.delete()
    Product.query.delete()
    Category.query.delete()
    User.query.delete()
    db.session.commit()

    # --- Categories (same as seed.sql) ------------------------------------
    electronics = Category(
        category_name="Electronics",
        description="Gadgets, audio gear, and everyday tech accessories",
    )
    apparel = Category(
        category_name="Apparel", description="Daily wear, outerwear, and basics"
    )
    home_living = Category(
        category_name="Home & Living",
        description="Desk accessories, drinkware, and home essentials",
    )
    fitness = Category(
        category_name="Fitness", description="Workout gear and active accessories"
    )
    db.session.add_all([electronics, apparel, home_living, fitness])
    db.session.flush()

    # --- Products (same catalog as seed.sql) ------------------------------
    keyboard = Product(
        category_id=electronics.category_id,
        product_name="Wireless Mechanical Keyboard",
        sku="RVS-ELEC-001",
        price=750000,
        stock_quantity=18,
    )
    hub = Product(
        category_id=electronics.category_id,
        product_name="USB-C Multiport Hub",
        sku="RVS-ELEC-002",
        price=320000,
        stock_quantity=35,
    )
    hoodie = Product(
        category_id=apparel.category_id,
        product_name="Heavyweight Cotton Hoodie",
        sku="RVS-APRL-001",
        price=285000,
        stock_quantity=24,
    )
    chino_shorts = Product(
        category_id=apparel.category_id,
        product_name="Everyday Chino Shorts",
        sku="RVS-APRL-002",
        price=195000,  # fixed per mentor feedback
        stock_quantity=12,
    )
    tumbler = Product(
        category_id=home_living.category_id,
        product_name="Insulated Stainless Tumbler",
        sku="RVS-HOME-001",
        price=165000,
        stock_quantity=40,
    )
    yoga_mat = Product(
        category_id=fitness.category_id,
        product_name="Non-Slip Yoga Mat",
        sku="RVS-FIT-001",
        price=210000,
        stock_quantity=15,
    )
    db.session.add_all([keyboard, hub, hoodie, chino_shorts, tumbler, yoga_mat])
    db.session.flush()

    # --- Users (same as seed.sql) ------------------------------------------
    nadia = User(
        full_name="Nadia Pratiwi",
        email="nadia.pratiwi@example.com",
        password_hash=generate_password_hash("password123"),
        role="admin",
    )
    raka = User(
        full_name="Raka Saputra",
        email="raka.saputra@example.com",
        password_hash=generate_password_hash("password123"),
    )
    siti = User(
        full_name="Siti Rahmawati",
        email="siti.rahma@example.com",
        password_hash=generate_password_hash("password123"),
    )
    db.session.add_all([nadia, raka, siti])
    db.session.flush()

    # --- Orders (rows only; products linked below via order_items) --------
    now = datetime.now(timezone.utc)

    order1 = Order(
        user_id=nadia.user_id,
        order_status="paid",
        total_amount=1070000,
        ordered_at=now - timedelta(days=6),
    )
    order2 = Order(
        user_id=raka.user_id,
        order_status="shipped",
        total_amount=285000,
        ordered_at=now - timedelta(days=4),
    )
    order3 = Order(
        user_id=siti.user_id,
        order_status="pending",
        total_amount=360000,
        ordered_at=now - timedelta(days=1),
    )
    order4 = Order(
        user_id=nadia.user_id,
        order_status="paid",
        total_amount=210000,
        ordered_at=now,
    )
    db.session.add_all([order1, order2, order3, order4])
    db.session.flush()

    # --- order_items: insert directly so quantity/unit_price (NOT NULL)
    #     are set in the same statement as the FK pair. Order 1 and Order 3
    #     each link to MULTIPLE products -> proves the many-to-many relation.
    db.session.execute(
        order_items.insert(),
        [
            {"order_id": order1.order_id, "product_id": keyboard.product_id, "quantity": 1, "unit_price": keyboard.price},
            {"order_id": order1.order_id, "product_id": hub.product_id, "quantity": 1, "unit_price": hub.price},
            {"order_id": order2.order_id, "product_id": hoodie.product_id, "quantity": 1, "unit_price": hoodie.price},
            {"order_id": order3.order_id, "product_id": tumbler.product_id, "quantity": 1, "unit_price": tumbler.price},
            {"order_id": order3.order_id, "product_id": chino_shorts.product_id, "quantity": 1, "unit_price": chino_shorts.price},
            {"order_id": order4.order_id, "product_id": yoga_mat.product_id, "quantity": 1, "unit_price": yoga_mat.price},
        ],
    )
    db.session.commit()

    print("Seed complete:")
    print(f"  categories: {Category.query.count()}")
    print(f"  products:   {Product.query.count()}")
    print(f"  users:      {User.query.count()}")
    print(f"  orders:     {Order.query.count()}")
    item_count = len(db.session.execute(order_items.select()).fetchall())
    print(f"  order_items rows: {item_count}")
