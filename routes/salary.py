from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from helpers import add_activity, pdf_response
from models import Employee, SalaryRecord


salary_bp = Blueprint("salary", __name__, url_prefix="/salary")


@salary_bp.route("/", methods=["GET", "POST"])
@login_required
def salary_home():
    employees = Employee.query.order_by(Employee.full_name).all()
    if request.method == "POST":
        employee_id = request.form.get("employee_id", type=int)
        month = request.form.get("month", "").strip()
        year = request.form.get("year", type=int)
        basic_salary = request.form.get("basic_salary", type=float)
        bonus = request.form.get("bonus", 0, type=float) or 0
        deductions = request.form.get("deductions", 0, type=float) or 0

        if not all([employee_id, month, year, basic_salary is not None]):
            flash("Please fill all required salary fields.", "danger")
        else:
            net_salary = basic_salary + bonus - deductions
            employee = Employee.query.get(employee_id)
            record = SalaryRecord(
                employee_id=employee_id,
                month=month,
                year=year,
                basic_salary=basic_salary,
                bonus=bonus,
                deductions=deductions,
                net_salary=net_salary,
                paid_on=date.today(),
                notes=request.form.get("notes", "").strip(),
            )
            db.session.add(record)
            add_activity(f"Generated salary record for {employee.full_name}", "bi-cash-coin")
            db.session.commit()
            flash("Salary record added successfully.", "success")
        return redirect(url_for("salary.salary_home"))

    records = SalaryRecord.query.order_by(SalaryRecord.year.desc(), SalaryRecord.id.desc()).all()
    return render_template("salary/index.html", employees=employees, records=records)


@salary_bp.route("/payslip/<int:record_id>")
@login_required
def payslip(record_id):
    record = SalaryRecord.query.get_or_404(record_id)
    rows = [
        {
            "Employee": record.employee.full_name,
            "Month": f"{record.month} {record.year}",
            "Basic": f"{record.basic_salary:.2f}",
            "Bonus": f"{record.bonus:.2f}",
            "Net": f"{record.net_salary:.2f}",
        }
    ]
    return pdf_response(f"payslip_{record.employee.employee_id}_{record.month}.pdf", "Employee Payslip", ["Employee", "Month", "Basic", "Bonus", "Net"], rows)
