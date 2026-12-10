from flask import Blueprint, render_template, session, redirect, url_for, flash, request
from extensions import db
from models.cart import Cart

cart = Blueprint("cart", __name__)


# VIEW CART
@cart.route("/cart")
def view_cart():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can access the cart.", "danger")
        return redirect(url_for("dashboard.home"))

    cart_items = Cart.query.filter_by(
        user_id=session["user_id"]
    ).all()

    subtotal = sum(
        float(item.product.price) * item.quantity
        for item in cart_items
    )

    # Delivery charge calculation
    if subtotal == 0:
        delivery_charge = 0
    elif subtotal < 199:
        delivery_charge = 30
    elif subtotal < 500:
        delivery_charge = 20
    else:
        delivery_charge = 0

    total = subtotal + delivery_charge

    return render_template(
        "cart.html",
        cart_items=cart_items,
        subtotal=subtotal,
        delivery_charge=delivery_charge,
        total=total
    )


# UPDATE CART QUANTITY
@cart.route("/update-cart/<int:cart_id>", methods=["POST"])
def update_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can update the cart.", "danger")
        return redirect(url_for("dashboard.home"))

    cart_item = Cart.query.filter_by(
        id=cart_id,
        user_id=session["user_id"]
    ).first_or_404()

    try:
        quantity = int(request.form.get("quantity", 1))

        if quantity < 1:
            raise ValueError

        if quantity > cart_item.product.stock:
            flash("Requested quantity exceeds available stock.", "danger")
            return redirect(url_for("cart.view_cart"))

        cart_item.quantity = quantity

        db.session.commit()

        flash("Cart quantity updated successfully!", "success")

    except ValueError:
        flash("Please enter a valid quantity.", "danger")

    except Exception:
        db.session.rollback()
        flash("Unable to update cart. Please try again.", "danger")

    return redirect(url_for("cart.view_cart"))


# REMOVE FROM CART
@cart.route("/remove-from-cart/<int:cart_id>", methods=["POST"])
def remove_from_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can remove cart items.", "danger")
        return redirect(url_for("dashboard.home"))

    cart_item = Cart.query.filter_by(
        id=cart_id,
        user_id=session["user_id"]
    ).first_or_404()

    try:
        db.session.delete(cart_item)
        db.session.commit()

        flash("Product removed from cart successfully!", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to remove product. Please try again.", "danger")

    return redirect(url_for("cart.view_cart"))