from flask import Blueprint, render_template, session, redirect, url_for, flash

dashboard = Blueprint("dashboard", __name__)

@dashboard.route("/dashboard")
def home():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    role = session.get("role")

    # Redirect admin to admin dashboard
    if role == "admin":
        return redirect(url_for("admin.dashboard"))

    # Allow only buyers and sellers
    if role not in ["buyer", "seller"]:
        session.clear()
        flash("Please login again.", "danger")
        return redirect(url_for("auth.login"))

    return render_template("dashboard.html", role=role)