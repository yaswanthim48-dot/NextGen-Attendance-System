
import os

from flask import Flask, redirect, url_for

from config import Config
from extensions import db, login_manager, cors
from models import User


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    os.makedirs(
        app.config["UPLOAD_FOLDER"],
        exist_ok=True
    )

    db.init_app(app)
    login_manager.init_app(app)
    cors.init_app(app)

    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.faculty import faculty_bp
    from routes.student import student_bp
    from routes.attendance import attendance_bp
    from routes.timetable import timetable_bp

    from routes.registration import registration_bp
    from routes.reports import reports_bp
    from routes.review import review_bp
    from routes.audit import audit_bp
    from routes.face_api import face_api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(timetable_bp)

    app.register_blueprint(registration_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(audit_bp)
    app.register_blueprint(face_api_bp)

    @app.route("/")
    def home():
        return redirect(url_for("auth.login"))

    @app.errorhandler(404)
    def not_found(error):
        return "Page not found", 404

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return "Internal server error", 500

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
