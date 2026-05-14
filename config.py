import os


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Central app configuration used by Flask."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "smart-ems-dev-secret-key")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "database", "employee_management.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 3 * 1024 * 1024
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
