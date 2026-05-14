from datetime import date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import extract

from extensions import db
from helpers import add_activity
from models import Attendance, Employee


attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@attendance_bp.route("/", methods=["GET", "POST"])
@login_required
def attendance_home():
    selected_date = request.args.get("date") or date.today().isoformat()

    if request.method == "POST":
        selected_date = request.form.get("attendance_date")
        attendance_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
        for employee in Employee.query.all():
            status = request.form.get(f"status_{employee.id}")
            remarks = request.form.get(f"remarks_{employee.id}", "").strip()
            if status:
                record = Attendance.query.filter_by(employee_id=employee.id, date=attendance_date).first()
                if not record:
                    record = Attendance(employee_id=employee.id, date=attendance_date)
                    db.session.add(record)
                record.status = status
                record.remarks = remarks
        add_activity(f"Marked attendance for {attendance_date}", "bi-calendar-check")
        db.session.commit()
        flash("Attendance saved successfully.", "success")
        return redirect(url_for("attendance.attendance_home", date=selected_date))

    employees = Employee.query.order_by(Employee.full_name).all()
    records = Attendance.query.filter_by(date=datetime.strptime(selected_date, "%Y-%m-%d").date()).all()
    record_map = {record.employee_id: record for record in records}
    history = Attendance.query.order_by(Attendance.date.desc()).limit(30).all()
    return render_template("attendance/index.html", employees=employees, record_map=record_map, selected_date=selected_date, history=history)


@attendance_bp.route("/monthly-report")
@login_required
def monthly_report():
    month = request.args.get("month", date.today().month, type=int)
    year = request.args.get("year", date.today().year, type=int)
    rows = []
    for employee in Employee.query.order_by(Employee.full_name).all():
        present = Attendance.query.filter_by(employee_id=employee.id, status="Present").filter(extract("month", Attendance.date) == month, extract("year", Attendance.date) == year).count()
        absent = Attendance.query.filter_by(employee_id=employee.id, status="Absent").filter(extract("month", Attendance.date) == month, extract("year", Attendance.date) == year).count()
        late = Attendance.query.filter_by(employee_id=employee.id, status="Late").filter(extract("month", Attendance.date) == month, extract("year", Attendance.date) == year).count()
        rows.append({"employee": employee, "present": present, "absent": absent, "late": late})
    return render_template("attendance/monthly_report.html", rows=rows, month=month, year=year)
