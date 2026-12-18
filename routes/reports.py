
import csv
import io

from flask import Blueprint, Response, render_template, jsonify
from flask_login import login_required, current_user

from models import Attendance, AttendanceSession


reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/reports"
)


def get_attendance_records():

    records = Attendance.query.join(
        AttendanceSession,
        Attendance.session_id == AttendanceSession.id
    ).order_by(
        Attendance.id.desc()
    ).all()

    if current_user.role == "faculty":
        records = [
            record for record in records
            if record.session
            and record.session.timetable
            and record.session.timetable.faculty_id == current_user.id
        ]

    return records


@reports_bp.route("/attendance", methods=["GET"])
@login_required
def attendance_report():

    if current_user.role not in ("admin", "faculty"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    records = get_attendance_records()

    return render_template(
        "reports.html",
        records=records
    )


@reports_bp.route("/attendance.csv", methods=["GET"])
@login_required
def attendance_csv():

    if current_user.role not in ("admin", "faculty"):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    records = get_attendance_records()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Student Name",
        "Roll Number",
        "Subject",
        "Date",
        "Status",
        "Start Verified",
        "End Verified"
    ])

    for record in records:

        timetable = record.session.timetable

        writer.writerow([
            record.student.name,
            record.student.roll_number or "",
            timetable.subject,
            record.session.session_date,
            record.attendance_status,
            record.start_verified,
            record.end_verified
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=attendance_report.csv"
        }
    )
