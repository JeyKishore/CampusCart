from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash, current_app
)

from extensions import db
from models.product import Product
from models.category import Category
from models.cart import Cart

from werkzeug.utils import secure_filename

import os
import uuid


products = Blueprint("products", __name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


# IMAGE VALIDATION
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# IMAGE UPLOAD
def save_product_image(image_file):

    if not image_file or not image_file.filename:
        return None

    if not allowed_file(image_file.filename):
        raise ValueError("Only JPG, JPEG, PNG and WEBP images are allowed.")

    extension = secure_filename(image_file.filename).rsplit(".", 1)[1].lower()

    filename = f"{uuid.uuid4().hex}.{extension}"

    upload_folder = os.path.join(
        current_app.root_path,
        "static",
        "uploads"
    )

    os.makedirs(upload_folder, exist_ok=True)

    image_file.save(os.path.join(upload_folder, filename))

    return filename


# IMAGE DELETE
def delete_product_image(filename):

    if not filename:
        return

    upload_folder = os.path.join(
        current_app.root_path,
        "static",
        "uploads"
    )

    image_path = os.path.join(upload_folder, filename)

    if os.path.isfile(image_path):
        os.remove(image_path)


# ADD PRODUCT
@products.route("/add-product", methods=["GET", "POST"])
def add_product():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        flash("Only sellers can add products.", "danger")
        return redirect(url_for("dashboard.home"))

    categories = Category.query.all()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "1").strip()
        category_id = request.form.get("category_id", "").strip()

        if not name or not price or not category_id:
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("products.add_product"))

        image_filename = None

        try:

            price_value = float(price)
            stock_value = int(stock)
            category_value = int(category_id)

            if price_value <= 0 or stock_value < 0:
                raise ValueError("Enter valid price and stock.")

            category = db.session.get(Category, category_value)

            if not category:
                raise ValueError("Please select a valid category.")

            image_file = request.files.get("image")

            if image_file and image_file.filename:
                image_filename = save_product_image(image_file)

            product = Product(
                seller_id=session["user_id"],
                category_id=category_value,
                name=name,
                description=description,
                price=price_value,
                stock=stock_value,
                image=image_filename,
                approval_status="Pending"
            )

            db.session.add(product)
            db.session.commit()

            flash(
                "Product submitted successfully! Waiting for admin approval.",
                "success"
            )

            return redirect(url_for("products.my_products"))

        except ValueError as error:

            db.session.rollback()

            if image_filename:
                delete_product_image(image_filename)

            flash(str(error) or "Please enter valid product details.", "danger")

        except Exception:

            db.session.rollback()

            if image_filename:
                delete_product_image(image_filename)

            flash("Unable to add product. Please try again.", "danger")

    return render_template(
        "add_product.html",
        categories=categories
    )


# MY PRODUCTS
@products.route("/my-products")
def my_products():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        return redirect(url_for("dashboard.home"))

    my_products = Product.query.filter_by(
        seller_id=session["user_id"]
    ).order_by(Product.created_at.desc()).all()

    return render_template(
        "my_products.html",
        products=my_products
    )


# EDIT PRODUCT AND RESUBMIT
@products.route("/edit-product/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        return redirect(url_for("dashboard.home"))

    product = Product.query.filter_by(
        id=product_id,
        seller_id=session["user_id"]
    ).first_or_404()

    categories = Category.query.all()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "").strip()
        category_id = request.form.get("category_id", "").strip()

        old_image = product.image
        new_image = None

        try:

            price_value = float(price)
            stock_value = int(stock)
            category_value = int(category_id)

            if not name or price_value <= 0 or stock_value < 0:
                raise ValueError("Please enter valid product details.")

            category = db.session.get(Category, category_value)

            if not category:
                raise ValueError("Please select a valid category.")

            image_file = request.files.get("image")

            if image_file and image_file.filename:
                new_image = save_product_image(image_file)
                product.image = new_image

            product.name = name
            product.description = description
            product.price = price_value
            product.stock = stock_value
            product.category_id = category_value

            # Send edited product for admin approval again
            product.approval_status = "Pending"
            product.rejection_reason = None
            product.reviewed_by = None
            product.reviewed_at = None

            db.session.commit()

            if new_image and old_image:
                delete_product_image(old_image)

            flash(
                "Product updated and resubmitted for admin approval!",
                "success"
            )

            return redirect(url_for("products.my_products"))

        except ValueError as error:

            db.session.rollback()

            if new_image:
                delete_product_image(new_image)

            flash(str(error), "danger")

        except Exception:

            db.session.rollback()

            if new_image:
                delete_product_image(new_image)

            flash("Unable to update product. Please try again.", "danger")

    return render_template(
        "edit_product.html",
        product=product,
        categories=categories
    )


# DELETE PRODUCT
@products.route("/delete-product/<int:product_id>", methods=["POST"])
def delete_product(product_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "seller":
        return redirect(url_for("dashboard.home"))

    product = Product.query.filter_by(
        id=product_id,
        seller_id=session["user_id"]
    ).first_or_404()

    image_filename = product.image

    try:

        db.session.delete(product)
        db.session.commit()

        if image_filename:
            delete_product_image(image_filename)

        flash("Product deleted successfully!", "success")

    except Exception:

        db.session.rollback()
        flash("Unable to delete product. Please try again.", "danger")

    return redirect(url_for("products.my_products"))


# BROWSE PRODUCTS - APPROVED ONLY
@products.route("/browse-products")
def browse_products():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    search = request.args.get("search", "").strip()
    category_id = request.args.get("category", "").strip()

    query = Product.query.filter(
        Product.stock > 0,
        Product.approval_status == "Approved"
    )

    if search:
        query = query.filter(
            Product.name.ilike(f"%{search}%")
        )

    if category_id:
        try:
            query = query.filter(
                Product.category_id == int(category_id)
            )
        except ValueError:
            flash("Invalid category selected.", "danger")

    all_products = query.order_by(
        Product.created_at.desc()
    ).all()

    categories = Category.query.all()

    return render_template(
        "browse_products.html",
        products=all_products,
        categories=categories,
        search=search,
        selected_category=category_id
    )


# PRODUCT DETAILS
@products.route("/product/<int:product_id>")
def product_details(product_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    product = Product.query.get_or_404(product_id)

    # Buyers can access approved products only
    if session.get("role") == "buyer":

        if product.approval_status != "Approved":
            flash("This product is not currently available.", "warning")
            return redirect(url_for("products.browse_products"))

    # Sellers can access only their own products
    if session.get("role") == "seller":

        if product.seller_id != session["user_id"]:
            flash("You cannot access another seller's product.", "danger")
            return redirect(url_for("dashboard.home"))

    return render_template(
        "product_details.html",
        product=product
    )


# ADD TO CART
@products.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "buyer":
        flash("Only buyers can add products to cart.", "danger")
        return redirect(url_for("dashboard.home"))

    product = Product.query.get_or_404(product_id)

    if product.approval_status != "Approved":
        flash("This product is not approved for purchase.", "danger")
        return redirect(url_for("products.browse_products"))

    if product.seller_id == session["user_id"]:
        flash("You cannot add your own product to cart.", "danger")
        return redirect(url_for("products.product_details", product_id=product.id))

    quantity = request.form.get("quantity", "1")

    try:

        quantity = int(quantity)

        if quantity < 1 or quantity > product.stock:
            raise ValueError

    except ValueError:

        flash("Invalid quantity.", "danger")
        return redirect(url_for("products.product_details", product_id=product.id))

    cart_item = Cart.query.filter_by(
        user_id=session["user_id"],
        product_id=product.id
    ).first()

    existing_quantity = cart_item.quantity if cart_item else 0

    if existing_quantity + quantity > product.stock:
        flash("Requested quantity exceeds available stock.", "danger")
        return redirect(url_for("products.product_details", product_id=product.id))

    if cart_item:
        cart_item.quantity += quantity

    else:
        cart_item = Cart(
            user_id=session["user_id"],
            product_id=product.id,
            quantity=quantity
        )

        db.session.add(cart_item)

    db.session.commit()

    flash("Product added to cart successfully!", "success")

    return redirect(url_for("cart.view_cart"))