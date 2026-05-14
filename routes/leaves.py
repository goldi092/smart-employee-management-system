from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from helpers import add_activity
from models import Employee, LeaveRequest


leaves_bp = Blueprint("leaves", __name__, url_prefix="/leaves")


@leaves_bp.route("/", methods=["GET", "POST"])
@login_required
def leaves_home():
    employees = Employee.query.order_by(Employee.full_name).all()
    if request.method == "POST":
        try:
            start_date = datetime.strptime(request.form.get("start_date"), "%Y-%m-%d").date()
            end_date = datetime.strptime(request.form.get("end_date"), "%Y-%m-%d").date()
        except (TypeError, ValueError):
            flash("Please enter valid leave dates.", "danger")
            return redirect(url_for("leaves.leaves_home"))

        if end_date < start_date:
            flash("End date cannot be before start date.", "danger")
            return redirect(url_for("leaves.leaves_home"))

        leave = LeaveRequest(
            employee_id=request.form.get("employee_id", type=int),
            leave_type=request.form.get("leave_type", "").strip(),
            start_date=start_date,
            end_date=end_date,
            reason=request.form.get("reason", "").strip(),
        )
        if not leave.employee_id or not leave.leave_type or not leave.reason:
            flash("Please fill all leave fields.", "danger")
        else:
            db.session.add(leave)
            add_activity(f"Leave request submitted for {leave.employee.full_name}", "bi-envelope-paper")
            db.session.commit()
            flash("Leave request submitted.", "success")
        return redirect(url_for("leaves.leaves_home"))

    requests = LeaveRequest.query.order_by(LeaveRequest.applied_on.desc()).all()
    return render_template("leaves/index.html", employees=employees, requests=requests)


@leaves_bp.route("/<int:leave_id>/<status>", methods=["POST"])
@login_required
def update_leave_status(leave_id, status):
    leave = LeaveRequest.query.get_or_404(leave_id)
    if status not in ["Approved", "Rejected"]:
        flash("Invalid leave status.", "danger")
    else:
        leave.status = status
        add_activity(f"{status} leave for {leave.employee.full_name}", "bi-check2-circle")
        db.session.commit()
        flash(f"Leave {status.lower()} successfully.", "success")
    return redirect(url_for("leaves.leaves_home"))
