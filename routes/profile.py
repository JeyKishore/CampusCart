from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from extensions import db
from models.profile import Profile

profile = Blueprint("profile", __name__)

@profile.route("/profile", methods=["GET", "POST"])
def view_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_profile = Profile.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if request.method == "POST":

        user_profile.full_name = request.form.get("full_name")
        user_profile.phone = request.form.get("phone")
        user_profile.address = request.form.get("address")

        db.session.commit()

        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile.view_profile"))

    return render_template("profile.html", user_profile=user_profile)