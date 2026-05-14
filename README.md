# Smart Employee Management System

A beginner-friendly full-stack Employee Management System built for a final-year college project using Flask, SQLite, SQLAlchemy, Flask-Login, HTML, CSS, JavaScript, Bootstrap, and Chart.js.

## Features

- Admin login/logout with password hashing and session management
- Dashboard with employee count, department count, attendance summary, salary summary, recent activities, and charts
- Employee CRUD with generated Employee IDs, profile photo upload, search, filters, and pagination
- Department management with employee assignment through employee forms
- Daily attendance marking, attendance history, and monthly attendance report
- Salary records, bonus/deductions, and PDF payslip generation
- Leave application, approval/rejection, history, and status tracking
- Reports export as CSV and PDF
- Dark mode toggle, responsive sidebar, alerts, and confirmation popups
- SQLite database with automatic table creation and sample data
- Bootstrap, Bootstrap Icons, and Chart.js are stored locally in `static/vendor/`

## Default Login

```text
Email: admin@example.com
Password: admin123
```

## Local Setup

```bash
git clone https://github.com/goldi092/smart-employee-management-system.git
cd smart-employee-management-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open the app in your browser:

```text
http://127.0.0.1:5000
```

If port `5000` is already busy, run:

```bash
flask --app app run --host 127.0.0.1 --port 5001
```

## Project Structure

```text
Smart Employee Management System/
├── app.py
├── config.py
├── extensions.py
├── helpers.py
├── requirements.txt
├── README.md
├── database/
│   └── seed.py
├── models/
│   └── __init__.py
├── routes/
│   ├── auth.py
│   ├── dashboard.py
│   ├── employees.py
│   ├── departments.py
│   ├── attendance.py
│   ├── salary.py
│   ├── leaves.py
│   ├── reports.py
│   └── profile.py
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── uploads/
├── templates/
└── uploads/
```

## Notes For Viva

- SQLAlchemy models define relationships between departments, employees, attendance, salary, and leave records.
- Flask-Login manages admin sessions.
- Passwords are stored as hashes, not plain text.
- `db.create_all()` automatically creates database tables.
- `database/seed.py` adds a default admin and demo entries when the database is empty.
- Reports use Python-generated CSV and PDF responses.
