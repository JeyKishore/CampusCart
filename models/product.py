from extensions import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)

    seller_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False
    )

    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, default=1)
    image = db.Column(db.String(255))

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    # Admin product approval fields
    approval_status = db.Column(
        db.String(20),
        nullable=False,
        default="Pending"
    )

    rejection_reason = db.Column(db.Text, nullable=True)

    reviewed_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    reviewed_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    seller = db.relationship(
        "User",
        foreign_keys=[seller_id],
        backref="products"
    )

    category = db.relationship(
        "Category",
        backref="products"
    )

    reviewer = db.relationship(
        "User",
        foreign_keys=[reviewed_by]
    )