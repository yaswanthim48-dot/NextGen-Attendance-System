
from datetime import date

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import (
    Timetable,
    AttendanceSession,
    Attendance
)


attendance_bp = Blueprint(
    "attendance",
    __name__,
    url_prefix="/attendance"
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

    existing = AttendanceSession.query.filter_by(
        timetable_id=timetable.id,
        session_date=date.today()
    ).first()

    if existing:
        return jsonify({
            "success": False,
            "message": "A session already exists for today.",
            "session_id": existing.id
        }), 409

    session = AttendanceSession(
        timetable_id=timetable.id,
        session_date=date.today(),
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
    ).order_by(
        AttendanceSession.id.desc()
    ).all()

    result = []

    for session in sessions:

        timetable = session.timetable

        if current_user.role == "faculty":
            if timetable.faculty_id != current_user.id:
                continue

        elif current_user.role == "student":
            if (
                timetable.department != current_user.department
                or timetable.section != current_user.section
            ):
                continue

        result.append({
            "session_id": session.id,
            "subject": timetable.subject,
            "classroom": timetable.classroom,
            "floor": timetable.floor,
            "date": session.session_date.isoformat(),
            "status": session.status
        })

    return jsonify({
        "success": True,
        "sessions": result
    })


# STUDENT START VERIFICATION
@attendance_bp.route(
    "/start/<int:session_id>",
    methods=["POST"]
)
@login_required
def start_attendance(session_id):

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Only students can verify attendance."
        }), 403

    session = db.session.get(
        AttendanceSession,
        session_id
    )

    if not session or session.status != "OPEN":
        return jsonify({
            "success": False,
            "message": "Session is not available."
        }), 404

    timetable = session.timetable

    if (
        timetable.department != current_user.department
        or timetable.section != current_user.section
    ):
        return jsonify({
            "success": False,
            "message": "This session is not assigned to your class."
        }), 403

    data = request.get_json(silent=True) or {}

    if data.get("face_verified") is not True:
        return jsonify({
            "success": False,
            "message": "Face verification is required."
        }), 400

    record = Attendance.query.filter_by(
        student_id=current_user.id,
        session_id=session.id
    ).first()

    if record and record.start_verified:
        return jsonify({
            "success": False,
            "message": "Start verification already completed."
        }), 409

    if not record:
        record = Attendance(
            student_id=current_user.id,
            session_id=session.id
        )
        db.session.add(record)

    record.start_verified = True
    record.attendance_status = "PENDING"

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Start verification recorded.",
        "status": record.attendance_status
    })


# STUDENT END VERIFICATION
@attendance_bp.route(
    "/end/<int:session_id>",
    methods=["POST"]
)
@login_required
def end_attendance(session_id):

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Only students can verify attendance."
        }), 403

    session = db.session.get(
        AttendanceSession,
        session_id
    )

    if not session or session.status != "OPEN":
        return jsonify({
            "success": False,
            "message": "Session is not available."
        }), 404

    timetable = session.timetable

    if (
        timetable.department != current_user.department
        or timetable.section != current_user.section
    ):
        return jsonify({
            "success": False,
            "message": "This session is not assigned to your class."
        }), 403

    record = Attendance.query.filter_by(
        student_id=current_user.id,
        session_id=session.id
    ).first()

    if not record or not record.start_verified:
        return jsonify({
            "success": False,
            "message": "Complete start verification first."
        }), 400

    if record.end_verified:
        return jsonify({
            "success": False,
            "message": "End verification already completed."
        }), 409

    data = request.get_json(silent=True) or {}

    if data.get("face_verified") is not True:
        return jsonify({
            "success": False,
            "message": "Face verification is required."
        }), 400

    record.end_verified = True
    record.attendance_status = "PENDING"

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "End verification recorded. Waiting for faculty to close the session.",
        "status": record.attendance_status
    })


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
    ).order_by(
        Attendance.id.desc()
    ).all()

    result = []

    for record in records:

        result.append({
            "attendance_id": record.id,
            "session_id": record.session_id,
            "start_verified": record.start_verified,
            "end_verified": record.end_verified,
            "status": record.attendance_status,
            "created_at": record.created_at.isoformat()
        })

    return jsonify({
        "success": True,
        "records": result
    })


# VIEW SESSION ATTENDANCE
@attendance_bp.route(
    "/session/<int:session_id>",
    methods=["GET"]
)
@login_required
def session_records(session_id):

    if current_user.role not in ("faculty", "admin"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    session = db.session.get(
        AttendanceSession,
        session_id
    )

    if not session:
        return jsonify({
            "success": False,
            "message": "Session not found."
        }), 404

    if (
        current_user.role == "faculty"
        and session.timetable.faculty_id != current_user.id
    ):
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
            "status": record.attendance_status
        })

    return jsonify({
        "success": True,
        "session_id": session.id,
        "records": result
    })


# CLOSE ATTENDANCE SESSION
@attendance_bp.route(
    "/close-session/<int:session_id>",
    methods=["POST"]
)
@login_required
def close_session(session_id):

    if current_user.role != "faculty":
        return jsonify({
            "success": False,
            "message": "Only faculty can close sessions."
        }), 403

    session = db.session.get(
        AttendanceSession,
        session_id
    )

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

        elif record.start_verified or record.end_verified:
            record.attendance_status = "PARTIAL"

        else:
            record.attendance_status = "ABSENT"

    session.status = "CLOSED"

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Attendance session closed successfully."
    })
