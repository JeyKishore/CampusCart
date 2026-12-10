from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from extensions import db
from models.user import User
from models.profile import Profile

auth = Blueprint("auth", __name__)


# REGISTER
@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "buyer")

        if not username or not email or not password:
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
            return redirect(url_for("auth.register"))

        if role not in ["buyer", "seller"]:
            flash("Invalid account type.", "danger")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered!", "danger")
            return redirect(url_for("auth.register"))

        try:
            new_user = User(
                username=username,
                email=email,
                role=role
            )

            new_user.set_password(password)

            db.session.add(new_user)
            db.session.flush()

            new_profile = Profile(user_id=new_user.id)

            db.session.add(new_profile)
            db.session.commit()

            flash("Registration successful! Please login.", "success")

            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()
            flash("Something went wrong. Please try again.", "danger")

    return render_template("register.html")


# LOGIN
@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            session.clear()

            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role

            flash("Welcome back!", "success")

            if user.role == "admin":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("dashboard.home"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")

# LOGOUT
@auth.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))