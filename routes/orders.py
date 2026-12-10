from flask import (
    Blueprint, render_template, request,
    session, redirect, url_for, flash
)

from extensions import db
from models.order import Order, OrderItem


orders = Blueprint("orders", __name__)


FULFILLMENT_STATUSES = [
    "Placed",
    "Processing",
    "Packed",
    "Shipped",
    "Out for Delivery",
    "Delivered",
    "Cancelled"
]


# ==========================================
# BUYER ORDER HISTORY
# ==========================================

@orders.route("/my-orders")
def my_orders():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can view their orders.", "danger")
        return redirect(url_for("dashboard.home"))

    buyer_orders = Order.query.filter_by(
        buyer_id=session["user_id"]
    ).order_by(Order.created_at.desc()).all()

    return render_template(
        "my_orders.html",
        orders=buyer_orders
    )


# ==========================================
# BUYER ORDER DETAILS
# ==========================================

@orders.route("/order-details/<int:order_id>")
def order_details(order_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can view their orders.", "danger")
        return redirect(url_for("dashboard.home"))

    order = Order.query.filter_by(
        id=order_id,
        buyer_id=session["user_id"]
    ).first_or_404()

    return render_template(
        "order_details.html",
        order=order
    )


# ==========================================
# SELLER ORDER LIST
# ==========================================

@orders.route("/seller/orders")
def seller_orders():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        flash("Only sellers can access this page.", "danger")
        return redirect(url_for("dashboard.home"))

    seller_orders_list = (
        Order.query
        .join(OrderItem)
        .filter(OrderItem.seller_id == session["user_id"])
        .distinct()
        .order_by(Order.created_at.desc())
        .all()
    )

    return render_template(
        "seller_orders.html",
        orders=seller_orders_list
    )


# ==========================================
# SELLER ORDER DETAILS
# ==========================================

@orders.route("/seller/order/<int:order_id>")
def seller_order_details(order_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        flash("Only sellers can access this page.", "danger")
        return redirect(url_for("dashboard.home"))

    order = Order.query.filter_by(id=order_id).first_or_404()

    seller_items = OrderItem.query.filter_by(
        order_id=order_id,
        seller_id=session["user_id"]
    ).all()

    if not seller_items:
        flash("You do not have products in this order.", "danger")
        return redirect(url_for("orders.seller_orders"))

    return render_template(
        "seller_order_details.html",
        order=order,
        items=seller_items,
        statuses=FULFILLMENT_STATUSES
    )


# ==========================================
# SELLER UPDATE FULFILLMENT STATUS
# ==========================================

@orders.route(
    "/seller/update-order-status/<int:item_id>",
    methods=["POST"]
)
def update_fulfillment_status(item_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        flash("Only sellers can update fulfillment status.", "danger")
        return redirect(url_for("dashboard.home"))

    item = OrderItem.query.filter_by(
        id=item_id,
        seller_id=session["user_id"]
    ).first_or_404()

    new_status = request.form.get("fulfillment_status")

    if new_status not in FULFILLMENT_STATUSES:
        flash("Invalid order status.", "danger")
        return redirect(
            url_for(
                "orders.seller_order_details",
                order_id=item.order_id
            )
        )

    if item.fulfillment_status in ["Delivered", "Cancelled"]:
        flash("This order item can no longer be updated.", "warning")
        return redirect(
            url_for(
                "orders.seller_order_details",
                order_id=item.order_id
            )
        )

    item.fulfillment_status = new_status

    try:
        db.session.commit()
        flash("Order fulfillment status updated successfully!", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update order status.", "danger")

    return redirect(
        url_for(
            "orders.seller_order_details",
            order_id=item.order_id
        )
    )