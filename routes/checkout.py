from flask import (
    Blueprint, render_template, request,
    session, redirect, url_for, flash
)

from extensions import db
from models.cart import Cart
from models.product import Product
from models.order import Order, OrderItem

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
import uuid
import re

checkout = Blueprint("checkout", __name__)


def calculate_delivery(subtotal):

    if subtotal == 0:
        return Decimal("0.00")
    elif subtotal < Decimal("199"):
        return Decimal("30.00")
    elif subtotal < Decimal("500"):
        return Decimal("20.00")
    else:
        return Decimal("0.00")


# CHECKOUT PAGE
@checkout.route("/checkout", methods=["GET", "POST"])
def checkout_page():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can checkout.", "danger")
        return redirect(url_for("dashboard.home"))

    cart_items = Cart.query.filter_by(
        user_id=session["user_id"]
    ).all()

    if not cart_items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))

    subtotal = sum(
        Decimal(str(item.product.price)) * item.quantity
        for item in cart_items
    )

    delivery_charge = calculate_delivery(subtotal)

    total = subtotal + delivery_charge

    if request.method == "POST":

        receiver_name = request.form.get(
            "receiver_name", ""
        ).strip()

        phone = request.form.get(
            "phone", ""
        ).strip()

        address = request.form.get(
            "address", ""
        ).strip()

        payment_method = request.form.get(
            "payment_method", ""
        )

        # Validate delivery details
        if not receiver_name or not phone or not address:
            flash("Please fill all delivery details.", "danger")
            return redirect(url_for("checkout.checkout_page"))

        if not re.fullmatch(r"[0-9]{10}", phone):
            flash("Enter a valid 10-digit phone number.", "danger")
            return redirect(url_for("checkout.checkout_page"))

        if len(receiver_name) > 150 or len(address) > 5000:
            flash("Please check your delivery details.", "danger")
            return redirect(url_for("checkout.checkout_page"))

        if payment_method not in ["cod", "mock_online"]:
            flash("Please select a valid payment method.", "danger")
            return redirect(url_for("checkout.checkout_page"))

        try:

            # Re-fetch cart items before placing order
            cart_items = Cart.query.filter_by(
                user_id=session["user_id"]
            ).all()

            if not cart_items:
                flash("Your cart is empty.", "warning")
                return redirect(url_for("cart.view_cart"))

            # Verify available stock
            for item in cart_items:

                product = db.session.get(
                    Product, item.product_id
                )

                if not product or product.stock < item.quantity:
                    raise ValueError(
                        f"Insufficient stock for {item.product.name}."
                    )

            # Recalculate final amount
            subtotal = sum(
                Decimal(str(item.product.price)) * item.quantity
                for item in cart_items
            )

            delivery_charge = calculate_delivery(subtotal)

            total = subtotal + delivery_charge

            # Create order
            order = Order(
                order_number="CC" + uuid.uuid4().hex[:10].upper(),
                buyer_id=session["user_id"],
                receiver_name=receiver_name,
                phone=phone,
                address=address,
                subtotal=subtotal,
                delivery_charge=delivery_charge,
                total_amount=total,
                payment_method=payment_method,
                payment_status=(
                    "Pending" if payment_method == "cod" else "Paid"
                ),
                order_status="Placed"
            )

            db.session.add(order)
            db.session.flush()

            # Create order items and calculate commission
            for item in cart_items:

                product = db.session.get(
                    Product, item.product_id
                )

                unit_price = Decimal(str(product.price))

                line_total = unit_price * item.quantity

                commission = (
                    line_total * Decimal("0.05")
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP
                )

                seller_amount = line_total - commission

                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    seller_id=product.seller_id,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    commission=commission,
                    seller_amount=seller_amount
                )

                db.session.add(order_item)

                # Reduce product stock
                product.stock -= item.quantity

            # Clear buyer cart
            for item in cart_items:
                db.session.delete(item)

            db.session.commit()

            flash("Your order has been placed successfully!", "success")

            return redirect(
                url_for(
                    "checkout.order_confirmation",
                    order_id=order.id
                )
            )

        except ValueError as error:

            db.session.rollback()

            flash(str(error), "danger")

            return redirect(url_for("checkout.checkout_page"))

        except Exception as error:

            db.session.rollback()

            print("ORDER ERROR:", error)

            flash(
                "Unable to place your order. Please try again.",
                "danger"
            )

            return redirect(url_for("checkout.checkout_page"))

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        subtotal=subtotal,
        delivery_charge=delivery_charge,
        total=total
    )


# ORDER CONFIRMATION
@checkout.route("/order-confirmation/<int:order_id>")
def order_confirmation(order_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    order = Order.query.filter_by(
        id=order_id,
        buyer_id=session["user_id"]
    ).first_or_404()

    return render_template(
        "order_confirmation.html",
        order=order
    )