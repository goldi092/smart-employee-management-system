from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from helpers import add_activity
from models import Department


departments_bp = Blueprint("departments", __name__, url_prefix="/departments")


@departments_bp.route("/", methods=["GET", "POST"])
@login_required
def list_departments():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if not name:
            flash("Department name is required.", "danger")
        elif Department.query.filter_by(name=name).first():
            flash("Department already exists.", "danger")
        else:
            db.session.add(Department(name=name, description=description))
            add_activity(f"Added department {name}", "bi-diagram-3")
            db.session.commit()
            flash("Department added successfully.", "success")
        return redirect(url_for("departments.list_departments"))

    departments = Department.query.order_by(Department.name).all()
    return render_template("departments/list.html", departments=departments)


@departments_bp.route("/<int:department_id>/edit", methods=["POST"])
@login_required
def edit_department(department_id):
    department = Department.query.get_or_404(department_id)
    name = request.form.get("name", "").strip()
    if not name:
        flash("Department name is required.", "danger")
    else:
        department.name = name
        department.description = request.form.get("description", "").strip()
        add_activity(f"Updated department {name}", "bi-pencil-square")
        db.session.commit()
        flash("Department updated successfully.", "success")
    return redirect(url_for("departments.list_departments"))


@departments_bp.route("/<int:department_id>/delete", methods=["POST"])
@login_required
def delete_department(department_id):
    department = Department.query.get_or_404(department_id)
    if department.employees:
        flash("Move employees to another department before deleting this department.", "warning")
    else:
        add_activity(f"Deleted department {department.name}", "bi-trash")
        db.session.delete(department)
        db.session.commit()
        flash("Department deleted successfully.", "success")
    return redirect(url_for("departments.list_departments"))
