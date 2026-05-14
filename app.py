import os

from flask import Flask, render_template

from config import Config
from extensions import db, login_manager
from models import User
from routes.attendance import attendance_bp
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.departments import departments_bp
from routes.employees import employees_bp
from routes.leaves import leaves_bp
from routes.profile import profile_bp
from routes.reports import reports_bp
from routes.salary import salary_bp


def create_app():
    """Application factory keeps setup clean and easy to test."""

    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, "database"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(departments_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(salary_bp)
    app.register_blueprint(leaves_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(profile_bp)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500

    with app.app_context():
        db.create_all()
        from database.seed import seed_database

        seed_database()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
