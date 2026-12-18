
from flask import Flask, redirect, url_for
from config import Config
from extensions import db, login_manager, cors

from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.face_api import face_bp
from routes.faculty import faculty_bp
from routes.student import student_bp
from routes.registration import registration_bp
from routes.timetable import timetable_bp
from routes.attendance import attendance_bp
from routes.reports import reports_bp
from routes.review import review_bp
from routes.audit import audit_bp
from routes.location_api import location_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    cors.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(face_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(registration_bp)
    app.register_blueprint(timetable_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(audit_bp)
    app.register_blueprint(location_bp)

    @app.route("/")
    def home():
        return redirect(url_for("auth.login"))

    @app.errorhandler(404)
    def page_not_found(error):
        return "Page not found", 404

    @app.errorhandler(500)
    def server_error(error):
        return "Internal Server Error. Check VS Code terminal.", 500

    return app


app = create_app()


if __name__ == "__main__":

    with app.app_context():
        import models
        db.create_all()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        ssl_context=("cert.pem", "key.pem")
    )
