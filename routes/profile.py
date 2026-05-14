from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from helpers import add_activity


profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", "").strip()
        current_user.email = request.form.get("email", "").strip().lower()
        current_user.phone = request.form.get("phone", "").strip()

        new_password = request.form.get("new_password", "")
        if new_password:
            if len(new_password) < 6:
                flash("Password must be at least 6 characters.", "danger")
                return redirect(url_for("profile.profile"))
            current_user.set_password(new_password)

        add_activity("Admin profile updated", "bi-person-gear")
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile.profile"))

    return render_template("profile/index.html")
