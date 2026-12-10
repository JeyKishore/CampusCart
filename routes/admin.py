from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from extensions import db
from models.user import User
from models.product import Product
from models.order import Order
from datetime import datetime

admin = Blueprint("admin", __name__)


# Admin access protection
def admin_required():
    return (
        "user_id" in session
        and session.get("role") == "admin"
    )


# Admin Dashboard
@admin.route("/admin")
def dashboard():

    if not admin_required():
        flash("Admin access required.", "danger")
        return redirect(url_for("auth.login"))

    total_users = User.query.filter(User.role != "admin").count()
    total_sellers = User.query.filter_by(role="seller").count()
    total_buyers = User.query.filter_by(role="buyer").count()

    total_products = Product.query.count()

    pending_products = Product.query.filter_by(
        approval_status="Pending"
    ).count()

    approved_products = Product.query.filter_by(
        approval_status="Approved"
    ).count()

    rejected_products = Product.query.filter_by(
        approval_status="Rejected"
    ).count()

    total_orders = Order.query.count()

    total_commission = sum(
        float(item.commission)
        for order in Order.query.all()
        for item in order.items
    )

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_sellers=total_sellers,
        total_buyers=total_buyers,
        total_products=total_products,
        pending_products=pending_products,
        approved_products=approved_products,
        rejected_products=rejected_products,
        total_orders=total_orders,
        total_commission=total_commission
    )


# View Pending Products
@admin.route("/admin/products/pending")
def pending_products():

    if not admin_required():
        flash("Admin access required.", "danger")
        return redirect(url_for("auth.login"))

    products = Product.query.filter_by(
        approval_status="Pending"
    ).order_by(Product.created_at.asc()).all()

    return render_template(
        "admin_pending_products.html",
        products=products
    )


# Approve Product
@admin.route("/admin/product/approve/<int:product_id>", methods=["POST"])
def approve_product(product_id):

    if not admin_required():
        flash("Admin access required.", "danger")
        return redirect(url_for("auth.login"))

    product = Product.query.get_or_404(product_id)

    if product.approval_status not in ["Pending", "Resubmitted"]:
        flash("This product is not awaiting approval.", "warning")
        return redirect(url_for("admin.pending_products"))

    product.approval_status = "Approved"
    product.rejection_reason = None
    product.reviewed_by = session["user_id"]
    product.reviewed_at = datetime.utcnow()

    db.session.commit()

    flash("Product approved successfully!", "success")

    return redirect(url_for("admin.pending_products"))


# Reject Product
@admin.route("/admin/product/reject/<int:product_id>", methods=["POST"])
def reject_product(product_id):

    if not admin_required():
        flash("Admin access required.", "danger")
        return redirect(url_for("auth.login"))

    product = Product.query.get_or_404(product_id)

    reason = request.form.get("rejection_reason", "").strip()

    if product.approval_status not in ["Pending", "Resubmitted"]:
        flash("This product is not awaiting approval.", "warning")
        return redirect(url_for("admin.pending_products"))

    if not reason:
        flash("Please provide a rejection reason.", "danger")
        return redirect(url_for("admin.pending_products"))

    product.approval_status = "Rejected"
    product.rejection_reason = reason
    product.reviewed_by = session["user_id"]
    product.reviewed_at = datetime.utcnow()

    db.session.commit()

    flash("Product rejected. Seller can now view the reason.", "success")

    return redirect(url_for("admin.pending_products"))
# ORDER MANAGEMENT

ORDER_STATUSES = [
    "Placed",
    "Processing",
    "Shipped",
    "Out for Delivery",
    "Delivered",
    "Cancelled"
]


# VIEW ALL ORDERS
@admin.route("/admin/orders")
def manage_orders():

    if not admin_required():
        flash("Admin access required.", "danger")
        return redirect(url_for("auth.login"))

    all_orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()

    return render_template(
        "admin_orders.html",
        orders=all_orders,
        order_statuses=ORDER_STATUSES
    )


# UPDATE ORDER TRACKING STATUS
@admin.route(
    "/admin/update-order/<int:order_id>",
    methods=["POST"]
)
def update_order_status(order_id):

    if not admin_required():
        flash("Admin access required.", "danger")
        return redirect(url_for("auth.login"))

    order = Order.query.get_or_404(order_id)

    new_status = request.form.get("order_status", "").strip()

    if new_status not in ORDER_STATUSES:
        flash("Invalid order status.", "danger")
        return redirect(url_for("admin.manage_orders"))

    order.order_status = new_status

    db.session.commit()

    flash(
        f"Order {order.order_number} updated successfully!",
        "success"
    )

    return redirect(url_for("admin.manage_orders"))