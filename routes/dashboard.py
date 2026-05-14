from datetime import date

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from models import Activity, Attendance, Department, Employee, SalaryRecord


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def dashboard():
    today = date.today()
    total_employees = Employee.query.count()
    departments_count = Department.query.count()

    attendance_summary = {
        "Present": Attendance.query.filter_by(date=today, status="Present").count(),
        "Absent": Attendance.query.filter_by(date=today, status="Absent").count(),
        "Late": Attendance.query.filter_by(date=today, status="Late").count(),
    }
    total_salary = SalaryRecord.query.with_entities(func.coalesce(func.sum(SalaryRecord.net_salary), 0)).scalar()
    recent_activities = Activity.query.order_by(Activity.created_at.desc()).limit(6).all()

    department_rows = (
        Department.query.outerjoin(Employee)
        .with_entities(Department.name, func.count(Employee.id))
        .group_by(Department.id)
        .all()
    )
    salary_rows = (
        SalaryRecord.query.with_entities(SalaryRecord.month, func.coalesce(func.sum(SalaryRecord.net_salary), 0))
        .group_by(SalaryRecord.month)
        .all()
    )
    department_graph = [[name, count] for name, count in department_rows]
    salary_graph = [[month, total] for month, total in salary_rows]

    return render_template(
        "dashboard.html",
        total_employees=total_employees,
        departments_count=departments_count,
        attendance_summary=attendance_summary,
        total_salary=total_salary,
        recent_activities=recent_activities,
        department_graph=department_graph,
        salary_graph=salary_graph,
    )
