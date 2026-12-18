
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import User, Timetable


timetable_bp = Blueprint(
    "timetable",
    __name__,
    url_prefix="/timetable"
)

VALID_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]


@timetable_bp.route("/", methods=["GET"])
@login_required
def timetable_list():

    if current_user.role not in ["admin", "faculty"]:
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    query = Timetable.query

    if current_user.role == "faculty":
        query = query.filter_by(
            faculty_id=current_user.id
        )

    records = query.all()

    result = []

    for item in records:
        result.append({
            "id": item.id,
            "faculty_id": item.faculty_id,
            "faculty": item.faculty.name if item.faculty else None,
            "subject": item.subject,
            "classroom": item.classroom,
            "floor": item.floor,
            "day": item.day,
            "start_time": item.start_time,
            "end_time": item.end_time,
            "department": item.department,
            "section": item.section
        })

    return jsonify({
        "success": True,
        "timetable": result
    })


@timetable_bp.route("/", methods=["POST"])
@login_required
def create_timetable():

    if current_user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Only admin can create timetable."
        }), 403

    data = request.get_json(silent=True) or {}

    required_fields = [
        "faculty_id",
        "subject",
        "classroom",
        "floor",
        "day",
        "start_time",
        "end_time",
        "department",
        "section"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "success": False,
                "message": f"{field} is required."
            }), 400

    if data["day"] not in VALID_DAYS:
        return jsonify({
            "success": False,
            "message": "Invalid day."
        }), 400

    faculty = db.session.get(
        User,
        data["faculty_id"]
    )

    if not faculty or faculty.role != "faculty":
        return jsonify({
            "success": False,
            "message": "Invalid faculty."
        }), 400

    item = Timetable(
        faculty_id=faculty.id,
        subject=data["subject"],
        classroom=data["classroom"],
        floor=data["floor"],
        day=data["day"],
        start_time=data["start_time"],
        end_time=data["end_time"],
        department=data["department"],
        section=data["section"]
    )

    db.session.add(item)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Timetable created successfully.",
        "id": item.id
    }), 201


@timetable_bp.route(
    "/<int:timetable_id>",
    methods=["DELETE"]
)
@login_required
def delete_timetable(timetable_id):

    if current_user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Only admin can delete timetable."
        }), 403

    item = db.session.get(
        Timetable,
        timetable_id
    )

    if not item:
        return jsonify({
            "success": False,
            "message": "Timetable not found."
        }), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Timetable deleted successfully."
    })
