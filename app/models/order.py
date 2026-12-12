from datetime import datetime, timezone

from app.extensions import db
from app.models.associations import order_items


class Order(db.Model):
    __tablename__ = "orders"

    order_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    order_status = db.Column(db.String(30), nullable=False, default="pending")
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    ordered_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        db.CheckConstraint("total_amount >= 0", name="ck_orders_total_amount_nonneg"),
    )

    user = db.relationship("User", back_populates="orders")
    products = db.relationship(
        "Product", secondary=order_items, back_populates="orders"
    )

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "user_id": self.user_id,
            "order_status": self.order_status,
            "total_amount": float(self.total_amount),
            "ordered_at": self.ordered_at.isoformat(),
            "product_ids": [p.product_id for p in self.products],
        }

    def __repr__(self):
        return f"<Order {self.order_id} user={self.user_id}>"
