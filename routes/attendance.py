
from datetime import date, datetime, timedelta

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import Timetable, AttendanceSession, Attendance


attendance_bp = Blueprint(
    "attendance",
    __name__,
    url_prefix="/attendance"
)


def current_local_time():
    return datetime.now()


def parse_class_time(value):
    return datetime.strptime(value, "%H:%M").time()


def get_time_window(session, event_type):
    timetable = session.timetable

    if event_type == "START":
        start = parse_class_time(timetable.start_time)
        beginning = datetime.combine(session.session_date, start)
        return beginning, beginning + timedelta(minutes=10)

    end = parse_class_time(timetable.end_time)
    beginning = datetime.combine(session.session_date, end)
    return beginning, beginning + timedelta(minutes=5)


def student_can_access_session(session):
    timetable = session.timetable

    return (
        timetable.department == current_user.department
        and timetable.section == current_user.section
    )


# CREATE ATTENDANCE SESSION
@attendance_bp.route("/create-session", methods=["POST"])
@login_required
def create_session():

    if current_user.role != "faculty":
        return jsonify({
            "success": False,
            "message": "Only faculty can create sessions."
        }), 403

    data = request.get_json(silent=True) or {}
    timetable_id = data.get("timetable_id")

    if not timetable_id:
        return jsonify({
            "success": False,
            "message": "Timetable ID is required."
        }), 400

    timetable = db.session.get(Timetable, timetable_id)

    if not timetable:
        return jsonify({
            "success": False,
            "message": "Timetable not found."
        }), 404

    if timetable.faculty_id != current_user.id:
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    today = date.today()

    existing = AttendanceSession.query.filter_by(
        timetable_id=timetable.id,
        session_date=today
    ).first()

    if existing:
        return jsonify({
            "success": False,
            "message": "A session already exists for today.",
            "session_id": existing.id
        }), 409

    session = AttendanceSession(
        timetable_id=timetable.id,
        session_date=today,
        status="OPEN"
    )

    db.session.add(session)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Attendance session created.",
        "session_id": session.id
    }), 201


# VIEW OPEN SESSIONS
@attendance_bp.route("/sessions", methods=["GET"])
@login_required
def get_sessions():

    if current_user.role not in ("faculty", "student", "admin"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    sessions = AttendanceSession.query.filter_by(
        status="OPEN"
    ).order_by(AttendanceSession.id.desc()).all()

    result = []

    for session in sessions:
        timetable = session.timetable

        if current_user.role == "faculty":
            if timetable.faculty_id != current_user.id:
                continue

        if current_user.role == "student":
            if not student_can_access_session(session):
                continue

        result.append({
            "session_id": session.id,
            "subject": timetable.subject,
            "classroom": timetable.classroom,
            "floor": timetable.floor,
            "date": session.session_date.isoformat(),
            "start_time": timetable.start_time,
            "end_time": timetable.end_time,
            "status": session.status
        })

    return jsonify({
        "success": True,
        "sessions": result
    })


# STUDENT START VERIFICATION
@attendance_bp.route("/start/<int:session_id>", methods=["POST"])
@login_required
def start_attendance(session_id):

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Only students can verify attendance."
        }), 403

    session = db.session.get(AttendanceSession, session_id)

    if not session or session.status != "OPEN":
        return jsonify({
            "success": False,
            "message": "Session is not available."
        }), 404

    if not student_can_access_session(session):
        return jsonify({
            "success": False,
            "message": "This session is not assigned to your class."
        }), 403

    return jsonify({
        "success": False,
        "verified": False,
        "message": (
            "Identity verification is not connected. "
            "Attendance was not marked."
        )
    }), 403


# STUDENT END VERIFICATION
@attendance_bp.route("/end/<int:session_id>", methods=["POST"])
@login_required
def end_attendance(session_id):

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Only students can verify attendance."
        }), 403

    session = db.session.get(AttendanceSession, session_id)

    if not session or session.status != "OPEN":
        return jsonify({
            "success": False,
            "message": "Session is not available."
        }), 404

    if not student_can_access_session(session):
        return jsonify({
            "success": False,
            "message": "This session is not assigned to your class."
        }), 403

    return jsonify({
        "success": False,
        "verified": False,
        "message": (
            "Identity verification is not connected. "
            "Attendance was not marked."
        )
    }), 403


# VIEW STUDENT ATTENDANCE
@attendance_bp.route("/my-records", methods=["GET"])
@login_required
def my_records():

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Only students can view records."
        }), 403

    records = Attendance.query.filter_by(
        student_id=current_user.id
    ).order_by(Attendance.id.desc()).all()

    result = []

    for record in records:
        result.append({
            "attendance_id": record.id,
            "session_id": record.session_id,
            "start_verified": record.start_verified,
            "end_verified": record.end_verified,
            "status": record.attendance_status,
            "review_status": record.review_status,
            "review_note": record.review_note,
            "created_at": (
                record.created_at.isoformat()
                if record.created_at else None
            )
        })

    return jsonify({
        "success": True,
        "records": result
    })


# VIEW SESSION ATTENDANCE
@attendance_bp.route("/session/<int:session_id>", methods=["GET"])
@login_required
def session_records(session_id):

    if current_user.role not in ("faculty", "admin"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    session = db.session.get(AttendanceSession, session_id)

    if not session:
        return jsonify({
            "success": False,
            "message": "Session not found."
        }), 404

    if current_user.role == "faculty":
        if session.timetable.faculty_id != current_user.id:
            return jsonify({
                "success": False,
                "message": "Access denied."
            }), 403

    records = Attendance.query.filter_by(
        session_id=session.id
    ).all()

    result = []

    for record in records:
        result.append({
            "student_id": record.student_id,
            "student_name": record.student.name,
            "roll_number": record.student.roll_number,
            "start_verified": record.start_verified,
            "end_verified": record.end_verified,
            "status": record.attendance_status,
            "review_status": record.review_status,
            "review_note": record.review_note
        })

    return jsonify({
        "success": True,
        "session_id": session.id,
        "records": result
    })


# CLOSE ATTENDANCE SESSION
@attendance_bp.route("/close-session/<int:session_id>", methods=["POST"])
@login_required
def close_session():

    if current_user.role != "faculty":
        return jsonify({
            "success": False,
            "message": "Only faculty can close sessions."
        }), 403

    session_id = request.view_args["session_id"]
    session = db.session.get(AttendanceSession, session_id)

    if not session:
        return jsonify({
            "success": False,
            "message": "Session not found."
        }), 404

    if session.timetable.faculty_id != current_user.id:
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    if session.status != "OPEN":
        return jsonify({
            "success": False,
            "message": "Session is already closed."
        }), 400

    records = Attendance.query.filter_by(
        session_id=session.id
    ).all()

    for record in records:

        if record.start_verified and record.end_verified:
            record.attendance_status = "PRESENT"
            record.review_status = "NOT_REQUIRED"
            record.review_note = None

        elif record.start_verified or record.end_verified:
            record.attendance_status = "PENDING"
            record.review_status = "REQUIRED"
            record.review_note = (
                "Only one verification is available. "
                "Faculty review required."
            )

        else:
            record.attendance_status = "ABSENT"
            record.review_status = "REQUIRED"
            record.review_note = (
                "No verification recorded. "
                "Faculty review required."
            )

    session.status = "CLOSED"
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Attendance session closed."
    }), 200
