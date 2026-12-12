from datetime import datetime, timezone

from app.extensions import db
from app.models.associations import order_items


class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.category_id"), nullable=False
    )
    product_name = db.Column(db.String(150), nullable=False)
    sku = db.Column(db.String(60), unique=True, nullable=False)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    category = db.relationship("Category", back_populates="products")
    orders = db.relationship(
        "Order", secondary=order_items, back_populates="products"
    )

    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_products_price_nonneg"),
        db.CheckConstraint(
            "stock_quantity >= 0", name="ck_products_stock_nonneg"
        ),
    )

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "category_id": self.category_id,
            "product_name": self.product_name,
            "sku": self.sku,
            "price": float(self.price),
            "stock_quantity": self.stock_quantity,
        }

    def __repr__(self):
        return f"<Product {self.product_id} {self.product_name}>"
