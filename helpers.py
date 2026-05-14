import csv
import io
import os
from datetime import datetime

from flask import Response, current_app
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from werkzeug.utils import secure_filename

from extensions import db
from models import Activity, Employee


def add_activity(message, icon="bi-info-circle"):
    """Save a small activity message for the dashboard feed."""

    db.session.add(Activity(message=message, icon=icon))


def generate_employee_code():
    """Generate readable IDs like EMP0001, EMP0002."""

    last_employee = Employee.query.order_by(Employee.id.desc()).first()
    next_id = 1 if not last_employee else last_employee.id + 1
    return f"EMP{next_id:04d}"


def allowed_file(filename):
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return extension in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


def save_uploaded_photo(file_storage):
    """Validate and save an uploaded employee profile photo."""

    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        raise ValueError("Only PNG, JPG, JPEG, GIF, or WEBP images are allowed.")
    filename = secure_filename(file_storage.filename)
    unique_name = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
    destination = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
    file_storage.save(destination)
    return unique_name


def csv_response(filename, rows, headers):
    """Build a downloadable CSV response from rows of dictionaries."""

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=headers)
    writer.writeheader()
    writer.writerows(rows)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


def pdf_response(filename, title, headers, rows):
    """Generate a simple PDF report using ReportLab."""

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, title)
    y -= 35

    pdf.setFont("Helvetica-Bold", 9)
    x_positions = [40, 145, 260, 375, 490]
    for index, header in enumerate(headers[:5]):
        pdf.drawString(x_positions[index], y, header[:18])
    y -= 18

    pdf.setFont("Helvetica", 8)
    for row in rows:
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 8)
        for index, header in enumerate(headers[:5]):
            value = str(row.get(header, ""))[:24]
            pdf.drawString(x_positions[index], y, value)
        y -= 16

    pdf.save()
    buffer.seek(0)
    return Response(
        buffer.read(),
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
