from datetime import date, timedelta

from extensions import db
from models import Activity, Attendance, Department, Employee, LeaveRequest, SalaryRecord, User


def seed_database():
    """Create a demo admin and sample rows only when the database is empty."""

    if not User.query.first():
        admin = User(name="College Admin", email="admin@example.com", phone="9876543210")
        admin.set_password("admin123")
        db.session.add(admin)

    if Department.query.count() == 0:
        departments = [
            Department(name="Human Resources", description="Recruitment and employee welfare"),
            Department(name="Information Technology", description="Software and infrastructure support"),
            Department(name="Finance", description="Payroll and company accounts"),
            Department(name="Operations", description="Daily business operations"),
        ]
        db.session.add_all(departments)
        db.session.flush()

        employees = [
            Employee(
                employee_id="EMP0001",
                full_name="Aarav Sharma",
                email="aarav.sharma@example.com",
                phone="9000011111",
                department_id=departments[1].id,
                designation="Software Engineer",
                joining_date=date.today() - timedelta(days=400),
                salary=52000,
                address="Pune, Maharashtra",
                gender="Male",
            ),
            Employee(
                employee_id="EMP0002",
                full_name="Meera Nair",
                email="meera.nair@example.com",
                phone="9000022222",
                department_id=departments[0].id,
                designation="HR Executive",
                joining_date=date.today() - timedelta(days=260),
                salary=42000,
                address="Kochi, Kerala",
                gender="Female",
            ),
            Employee(
                employee_id="EMP0003",
                full_name="Rohan Gupta",
                email="rohan.gupta@example.com",
                phone="9000033333",
                department_id=departments[2].id,
                designation="Accountant",
                joining_date=date.today() - timedelta(days=180),
                salary=46000,
                address="Jaipur, Rajasthan",
                gender="Male",
            ),
        ]
        db.session.add_all(employees)
        db.session.flush()

        today = date.today()
        db.session.add_all(
            [
                Attendance(employee_id=employees[0].id, date=today, status="Present", remarks="On time"),
                Attendance(employee_id=employees[1].id, date=today, status="Late", remarks="Traffic delay"),
                Attendance(employee_id=employees[2].id, date=today, status="Absent", remarks="No update"),
                SalaryRecord(
                    employee_id=employees[0].id,
                    month=today.strftime("%B"),
                    year=today.year,
                    basic_salary=52000,
                    bonus=2500,
                    deductions=1200,
                    net_salary=53300,
                    notes="Demo salary record",
                ),
                LeaveRequest(
                    employee_id=employees[1].id,
                    leave_type="Casual Leave",
                    start_date=today + timedelta(days=3),
                    end_date=today + timedelta(days=4),
                    reason="Family function",
                    status="Pending",
                ),
                Activity(message="Sample database entries created", icon="bi-database-check"),
            ]
        )

    db.session.commit()
