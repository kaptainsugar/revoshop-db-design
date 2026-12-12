"""
order_items association table.

Mirrors the Checkpoint 1 schema.sql exactly:
    CREATE TABLE order_items (
        order_item_id SERIAL PRIMARY KEY,
        order_id INTEGER NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
        product_id INTEGER NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
        UNIQUE (order_id, product_id)
    );

Modeled as a plain db.Table() (not a full model class), per the Checkpoint 2
brief ("order_items modeled as an association table via db.Table()"), while
keeping the original surrogate primary key `order_item_id` and the
UNIQUE(order_id, product_id) constraint from Checkpoint 1 so this is the
*same* table, not a redesign.
"""
from app.extensions import db

order_items = db.Table(
    "order_items",
    db.Column("order_item_id", db.Integer, primary_key=True),
    db.Column(
        "order_id",
        db.Integer,
        db.ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,
    ),
    db.Column(
        "product_id",
        db.Integer,
        db.ForeignKey("products.product_id", ondelete="RESTRICT"),
        nullable=False,
    ),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.UniqueConstraint("order_id", "product_id", name="uq_order_items_order_product"),
    db.CheckConstraint("quantity > 0", name="ck_order_items_quantity_positive"),
    db.CheckConstraint("unit_price >= 0", name="ck_order_items_unit_price_nonneg"),
)
