from flask import Blueprint, render_template
from flask_login import login_required, current_user

from models import Attendance


student_bp = Blueprint(
    "student",
    __name__,
    url_prefix="/student"
)


@student_bp.route("/")
@login_required
def dashboard():

    if current_user.role != "student":
        return "Access denied", 403

    records = Attendance.query.filter_by(
        student_id=current_user.id
    ).order_by(
        Attendance.id.desc()
    ).all()

    total = len(records)

    present = sum(
        1 for record in records
        if record.attendance_status == "PRESENT"
    )

    percentage = (
        round((present / total) * 100, 2)
        if total > 0 else 0
    )

    return render_template(
        "student.html",
        records=records,
        total=total,
        present=present,
        percentage=percentage
    )