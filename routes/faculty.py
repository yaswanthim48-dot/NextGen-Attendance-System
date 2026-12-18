from flask import Blueprint, render_template
from flask_login import login_required, current_user

from models import Timetable


faculty_bp = Blueprint(
    "faculty",
    __name__,
    url_prefix="/faculty"
)


@faculty_bp.route("/")
@login_required
def dashboard():

    if current_user.role != "faculty":
        return "Access denied", 403

    timetable = Timetable.query.filter_by(
        faculty_id=current_user.id
    ).order_by(
        Timetable.day,
        Timetable.start_time
    ).all()

    return render_template(
        "faculty.html",
        timetable=timetable
    )