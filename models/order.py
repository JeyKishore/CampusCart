from extensions import db
from datetime import datetime


class Order(db.Model):

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)

    order_number = db.Column(db.String(30), unique=True, nullable=False)

    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    receiver_name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    address = db.Column(db.Text, nullable=False)

    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    delivery_charge = db.Column(db.Numeric(10, 2), default=0)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)

    payment_method = db.Column(db.String(30), nullable=False)
    payment_status = db.Column(db.String(30), default="Pending")

    # Overall order status managed by admin
    order_status = db.Column(db.String(30), default="Placed")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    buyer = db.relationship("User", backref="orders")

    items = db.relationship(
        "OrderItem",
        backref="order",
        cascade="all, delete-orphan"
    )


class OrderItem(db.Model):

    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)

    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    quantity = db.Column(db.Integer, nullable=False)

    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    commission = db.Column(db.Numeric(10, 2), nullable=False)
    seller_amount = db.Column(db.Numeric(10, 2), nullable=False)

    # Individual seller fulfillment status
    fulfillment_status = db.Column(
        db.String(30),
        nullable=False,
        default="Placed"
    )

    product = db.relationship("Product")