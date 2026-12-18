
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import User, Timetable, Attendance, AttendanceSession

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@login_required
def dashboard():
    if current_user.role != "admin":
        return "Access denied", 403

    return render_template(
        "admin.html",
        total_students=User.query.filter_by(role="student").count(),
        total_faculty=User.query.filter_by(role="faculty").count(),
        total_timetable=Timetable.query.count(),
        total_attendance=Attendance.query.count()
    )


@admin_bp.route("/users", methods=["GET", "POST"])
@login_required
def users():
    if current_user.role != "admin":
        return "Access denied", 403

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip()
        roll_number = request.form.get("roll_number", "").strip() or None
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        section = request.form.get("section", "").strip()

        if not name or not email or not password:
            flash("Name, email and password are required.", "danger")
        elif role not in ("admin", "faculty", "student"):
            flash("Invalid role.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("Email already exists.", "danger")
        elif roll_number and User.query.filter_by(roll_number=roll_number).first():
            flash("Roll number already exists.", "danger")
        else:
            user = User(
                name=name,
                email=email,
                role=role,
                roll_number=roll_number,
                department=department,
                year=year,
                section=section
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("User created successfully.", "success")

    all_users = User.query.order_by(User.id.desc()).all()
    return render_template("users.html", users=all_users)


@admin_bp.route("/timetable", methods=["GET", "POST"])
@login_required
def timetable():
    if current_user.role != "admin":
        return "Access denied", 403

    if request.method == "POST":
        faculty_id = request.form.get("faculty_id", type=int)
        subject = request.form.get("subject", "").strip()
        classroom = request.form.get("classroom", "").strip()
        floor = request.form.get("floor", "").strip()
        day = request.form.get("day", "").strip()
        start_time = request.form.get("start_time", "").strip()
        end_time = request.form.get("end_time", "").strip()
        department = request.form.get("department", "").strip()
        section = request.form.get("section", "").strip()

        faculty = db.session.get(User, faculty_id) if faculty_id else None

        if not faculty or faculty.role != "faculty":
            flash("Please select a valid faculty.", "danger")
        elif not all([subject, classroom, floor, day, start_time, end_time, department, section]):
            flash("Please fill all timetable fields.", "danger")
        elif day not in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
            flash("Invalid day.", "danger")
        elif start_time >= end_time:
            flash("End time must be later than start time.", "danger")
        else:
            item = Timetable(
                faculty_id=faculty.id,
                subject=subject,
                classroom=classroom,
                floor=floor,
                day=day,
                start_time=start_time,
                end_time=end_time,
                department=department,
                section=section
            )
            db.session.add(item)
            db.session.commit()
            flash("Timetable added successfully.", "success")
            return redirect(url_for("admin.timetable"))

    faculty_list = User.query.filter_by(role="faculty").order_by(User.name).all()
    timetable_list = Timetable.query.order_by(Timetable.day, Timetable.start_time).all()

    return render_template(
        "timetable.html",
        faculty_list=faculty_list,
        timetable_list=timetable_list
    )


@admin_bp.route("/timetable/delete/<int:item_id>", methods=["POST"])
@login_required
def delete_timetable(item_id):
    if current_user.role != "admin":
        return "Access denied", 403

    item = db.session.get(Timetable, item_id)
    if not item:
        flash("Timetable entry not found.", "danger")
    else:
        linked_sessions = AttendanceSession.query.filter_by(timetable_id=item.id).first()
        if linked_sessions:
            flash("Cannot delete timetable entry because attendance sessions exist.", "danger")
        else:
            db.session.delete(item)
            db.session.commit()
            flash("Timetable deleted successfully.", "success")

    return redirect(url_for("admin.timetable"))
