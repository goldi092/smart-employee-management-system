from datetime import date

from flask import Blueprint, render_template, request
from flask_login import login_required

from helpers import csv_response, pdf_response
from models import Attendance, Employee, SalaryRecord


reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/")
@login_required
def reports_home():
    return render_template("reports/index.html")


@reports_bp.route("/<report_type>/<file_type>")
@login_required
def export_report(report_type, file_type):
    rows, headers, title = build_report(report_type)
    if file_type == "csv":
        return csv_response(f"{report_type}_report.csv", rows, headers)
    if file_type == "pdf":
        return pdf_response(f"{report_type}_report.pdf", title, headers, rows)
    return render_template("reports/index.html")


def build_report(report_type):
    if report_type == "employees":
        headers = ["Employee ID", "Name", "Email", "Department", "Designation"]
        rows = [
            {
                "Employee ID": employee.employee_id,
                "Name": employee.full_name,
                "Email": employee.email,
                "Department": employee.department.name,
                "Designation": employee.designation,
            }
            for employee in Employee.query.order_by(Employee.full_name).all()
        ]
        return rows, headers, "Employee Report"

    if report_type == "attendance":
        headers = ["Employee", "Date", "Status", "Remarks"]
        rows = [
            {
                "Employee": record.employee.full_name,
                "Date": record.date.isoformat(),
                "Status": record.status,
                "Remarks": record.remarks or "",
            }
            for record in Attendance.query.order_by(Attendance.date.desc()).all()
        ]
        return rows, headers, "Attendance Report"

    headers = ["Employee", "Month", "Year", "Net Salary", "Paid On"]
    rows = [
        {
            "Employee": record.employee.full_name,
            "Month": record.month,
            "Year": record.year,
            "Net Salary": f"{record.net_salary:.2f}",
            "Paid On": record.paid_on.isoformat() if record.paid_on else date.today().isoformat(),
        }
        for record in SalaryRecord.query.order_by(SalaryRecord.year.desc()).all()
    ]
    return rows, headers, "Salary Report"
