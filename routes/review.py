
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import Attendance, AttendanceSession


review_bp = Blueprint(
    "review",
    __name__,
    url_prefix="/review"
)


# VIEW PENDING FACULTY REVIEW RECORDS
@review_bp.route("/pending", methods=["GET"])
@login_required
def pending_records():

    if current_user.role not in ("admin", "faculty"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    records = Attendance.query.filter(
        Attendance.attendance_status.in_(
            ["PENDING", "PARTIAL", "ABSENT"]
        )
    ).order_by(
        Attendance.id.desc()
    ).all()

    result = []

    for record in records:

        session = db.session.get(
            AttendanceSession,
            record.session_id
        )

        if not session:
            continue

        timetable = session.timetable

        if (
            current_user.role == "faculty"
            and timetable.faculty_id != current_user.id
        ):
            continue

        # Already reviewed records are not shown.
        if record.review_status == "REVIEWED":
            continue

        result.append({
            "attendance_id": record.id,
            "student_id": record.student_id,
            "student_name": record.student.name,
            "roll_number": record.student.roll_number,
            "subject": timetable.subject,
            "classroom": timetable.classroom,
            "floor": timetable.floor,
            "date": session.session_date.isoformat(),
            "start_verified": record.start_verified,
            "end_verified": record.end_verified,
            "status": record.attendance_status,
            "review_status": record.review_status,
            "review_note": record.review_note
        })

    return jsonify({
        "success": True,
        "total_pending": len(result),
        "records": result
    })


# FACULTY / ADMIN REVIEW ATTENDANCE
@review_bp.route("/<int:attendance_id>", methods=["POST"])
@login_required
def update_attendance(attendance_id):

    if current_user.role not in ("admin", "faculty"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    record = db.session.get(
        Attendance,
        attendance_id
    )

    if not record:
        return jsonify({
            "success": False,
            "message": "Attendance record not found."
        }), 404

    session = db.session.get(
        AttendanceSession,
        record.session_id
    )

    if not session:
        return jsonify({
            "success": False,
            "message": "Attendance session not found."
        }), 404

    timetable = session.timetable

    if (
        current_user.role == "faculty"
        and timetable.faculty_id != current_user.id
    ):
        return jsonify({
            "success": False,
            "message": "You cannot review this record."
        }), 403

    if session.status != "CLOSED":
        return jsonify({
            "success": False,
            "message": "Close the session before reviewing."
        }), 400

    data = request.get_json(silent=True) or {}

    new_status = str(
        data.get("status", "")
    ).strip().upper()

    if new_status not in ("PRESENT", "ABSENT"):
        return jsonify({
            "success": False,
            "message": "Choose PRESENT or ABSENT."
        }), 400

    review_note = str(
        data.get("review_note", "")
    ).strip()

    if len(review_note) > 500:
        return jsonify({
            "success": False,
            "message": "Review note must be below 500 characters."
        }), 400

    record.attendance_status = new_status
    record.review_status = "REVIEWED"
    record.review_note = review_note or "Reviewed by faculty/admin."

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Attendance reviewed successfully.",
        "attendance_id": record.id,
        "status": record.attendance_status,
        "review_status": record.review_status,
        "review_note": record.review_note
    }), 200
