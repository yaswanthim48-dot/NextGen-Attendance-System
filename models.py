
from datetime import datetime, date

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    roll_number = db.Column(db.String(50), unique=True)
    department = db.Column(db.String(100))
    year = db.Column(db.String(20))
    section = db.Column(db.String(20))

    # Face registration template
    face_template = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Timetable(db.Model):
    __tablename__ = "timetable"

    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject = db.Column(db.String(120), nullable=False)
    classroom = db.Column(db.String(50), nullable=False)
    floor = db.Column(db.String(30))
    day = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    department = db.Column(db.String(100))
    section = db.Column(db.String(20))

    faculty = db.relationship("User", foreign_keys=[faculty_id])


class AttendanceSession(db.Model):
    __tablename__ = "attendance_sessions"

    id = db.Column(db.Integer, primary_key=True)
    timetable_id = db.Column(db.Integer, db.ForeignKey("timetable.id"), nullable=False)
    session_date = db.Column(db.Date, default=date.today, nullable=False)
    status = db.Column(db.String(20), default="OPEN")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    timetable = db.relationship("Timetable")

    classroom_latitude = db.Column(db.Float, nullable=True)
    classroom_longitude = db.Column(db.Float, nullable=True)
    allowed_radius = db.Column(db.Float, default=100)



class Attendance(db.Model):
    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey("attendance_sessions.id"), nullable=False)

    start_verified = db.Column(db.Boolean, default=False)
    end_verified = db.Column(db.Boolean, default=False)
    start_verified_at = db.Column(db.DateTime)
    end_verified_at = db.Column(db.DateTime)

    attendance_status = db.Column(db.String(20), default="PENDING")
    verification_method = db.Column(db.String(30), default="FACULTY")

    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    location_accuracy = db.Column(db.Float)
    location_verified = db.Column(db.Boolean, default=False)

    review_status = db.Column(db.String(20), default="NOT_REQUIRED")
    review_note = db.Column(db.String(500))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("User", foreign_keys=[student_id])
    session = db.relationship("AttendanceSession")

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "session_id",
            name="unique_student_session"
        ),
    )


class DailyFaceVerification(db.Model):
    __tablename__ = "daily_face_verifications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    verification_date = db.Column(db.Date, default=date.today, nullable=False)
    verified_at = db.Column(db.DateTime, default=datetime.utcnow)
    verification_status = db.Column(db.String(20), default="PENDING")
    verification_method = db.Column(db.String(30), default="FACE")

    student = db.relationship("User")

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "verification_date",
            name="unique_daily_face_verification"
        ),
    )


class OfflineAttendanceEvent(db.Model):
    __tablename__ = "offline_attendance_events"

    id = db.Column(db.Integer, primary_key=True)
    event_uuid = db.Column(db.String(100), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    session_id = db.Column(db.Integer, db.ForeignKey("attendance_sessions.id"), nullable=False)

    event_type = db.Column(db.String(20), nullable=False)
    event_time = db.Column(db.DateTime, nullable=False)
    received_at = db.Column(db.DateTime, default=datetime.utcnow)

    sync_status = db.Column(db.String(20), default="RECEIVED")
    result_message = db.Column(db.String(500))

    student = db.relationship("User")
    session = db.relationship("AttendanceSession")
