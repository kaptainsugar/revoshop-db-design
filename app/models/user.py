from datetime import datetime, timezone

from app.extensions import db


class User(db.Model):
    """
    Mirrors the Checkpoint 1 `users` table exactly (user_id, full_name,
    email, password_hash, created_at). The Checkpoint 2 brief describes
    this field as `username`; since Checkpoint 1 already defined it as
    `full_name`, that's the field kept here rather than introducing a
    second, redundant name column.
    """

    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    # Added via a dedicated second migration (see migrations/versions/
    # ..._add_role_column_to_user.py), generated via `flask db migrate` and
    # applied via `flask db upgrade`, to demonstrate an incremental schema
    # change rather than baking it into the initial migration.
    role = db.Column(db.String(20), nullable=False, server_default="customer")

    orders = db.relationship("Order", back_populates="user")

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "full_name": self.full_name,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
            "role": self.role,
        }

    def __repr__(self):
        return f"<User {self.user_id} {self.full_name}>"
