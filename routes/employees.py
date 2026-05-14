from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import or_

from extensions import db
from helpers import add_activity, generate_employee_code, save_uploaded_photo
from models import Department, Employee


employees_bp = Blueprint("employees", __name__, url_prefix="/employees")


def validate_employee_form(form, employee_id=None):
    required_fields = ["full_name", "email", "phone", "department_id", "designation", "joining_date", "salary", "address", "gender"]
    errors = []
    for field in required_fields:
        if not form.get(field):
            errors.append(f"{field.replace('_', ' ').title()} is required.")

    email = form.get("email", "").strip().lower()
    query = Employee.query.filter_by(email=email)
    if employee_id:
        query = query.filter(Employee.id != employee_id)
    if email and query.first():
        errors.append("Email already exists for another employee.")

    try:
        if form.get("salary"):
            float(form.get("salary"))
        if form.get("joining_date"):
            datetime.strptime(form.get("joining_date"), "%Y-%m-%d")
    except ValueError:
        errors.append("Please enter a valid salary and joining date.")
    return errors


@employees_bp.route("/")
@login_required
def list_employees():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()
    department_id = request.args.get("department", "", type=str)
    designation = request.args.get("designation", "").strip()

    query = Employee.query.join(Department)
    if search:
        query = query.filter(or_(Employee.full_name.ilike(f"%{search}%"), Employee.employee_id.ilike(f"%{search}%"), Employee.email.ilike(f"%{search}%")))
    if department_id:
        query = query.filter(Employee.department_id == int(department_id))
    if designation:
        query = query.filter(Employee.designation.ilike(f"%{designation}%"))

    employees = query.order_by(Employee.created_at.desc()).paginate(page=page, per_page=8, error_out=False)
    departments = Department.query.order_by(Department.name).all()
    designations = [row[0] for row in db.session.query(Employee.designation).distinct().all()]

    return render_template("employees/list.html", employees=employees, departments=departments, designations=designations)


@employees_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_employee():
    departments = Department.query.order_by(Department.name).all()
    if request.method == "POST":
        errors = validate_employee_form(request.form)
        try:
            photo = save_uploaded_photo(request.files.get("profile_photo"))
        except ValueError as error:
            errors.append(str(error))

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("employees/form.html", departments=departments, employee=None)

        employee = Employee(
            employee_id=generate_employee_code(),
            full_name=request.form["full_name"].strip(),
            email=request.form["email"].strip().lower(),
            phone=request.form["phone"].strip(),
            department_id=int(request.form["department_id"]),
            designation=request.form["designation"].strip(),
            joining_date=datetime.strptime(request.form["joining_date"], "%Y-%m-%d").date(),
            salary=float(request.form["salary"]),
            address=request.form["address"].strip(),
            gender=request.form["gender"],
            profile_photo=photo or "default-avatar.svg",
        )
        db.session.add(employee)
        add_activity(f"Added employee {employee.full_name}", "bi-person-plus")
        db.session.commit()
        flash("Employee added successfully.", "success")
        return redirect(url_for("employees.list_employees"))

    return render_template("employees/form.html", departments=departments, employee=None)


@employees_bp.route("/<int:employee_id>")
@login_required
def employee_detail(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    return render_template("employees/detail.html", employee=employee)


@employees_bp.route("/<int:employee_id>/edit", methods=["GET", "POST"])
@login_required
def edit_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    departments = Department.query.order_by(Department.name).all()

    if request.method == "POST":
        errors = validate_employee_form(request.form, employee_id=employee.id)
        try:
            photo = save_uploaded_photo(request.files.get("profile_photo"))
        except ValueError as error:
            errors.append(str(error))

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("employees/form.html", departments=departments, employee=employee)

        employee.full_name = request.form["full_name"].strip()
        employee.email = request.form["email"].strip().lower()
        employee.phone = request.form["phone"].strip()
        employee.department_id = int(request.form["department_id"])
        employee.designation = request.form["designation"].strip()
        employee.joining_date = datetime.strptime(request.form["joining_date"], "%Y-%m-%d").date()
        employee.salary = float(request.form["salary"])
        employee.address = request.form["address"].strip()
        employee.gender = request.form["gender"]
        if photo:
            employee.profile_photo = photo

        add_activity(f"Updated employee {employee.full_name}", "bi-pencil-square")
        db.session.commit()
        flash("Employee updated successfully.", "success")
        return redirect(url_for("employees.employee_detail", employee_id=employee.id))

    return render_template("employees/form.html", departments=departments, employee=employee)


@employees_bp.route("/<int:employee_id>/delete", methods=["POST"])
@login_required
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    add_activity(f"Deleted employee {employee.full_name}", "bi-trash")
    db.session.delete(employee)
    db.session.commit()
    flash("Employee deleted successfully.", "success")
    return redirect(url_for("employees.list_employees"))
