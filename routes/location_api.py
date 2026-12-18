
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from location import verify_location

location_bp = Blueprint(
    "location",
    __name__,
    url_prefix="/location"
)


@location_bp.route("/verify", methods=["POST"])
@login_required
def verify_student_location():

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Students only"
        }), 403

    data = request.get_json(silent=True) or {}

    try:
        latitude = float(data.get("latitude"))
        longitude = float(data.get("longitude"))
        accuracy = float(data.get("accuracy"))

        if not (-90 <= latitude <= 90):
            raise ValueError()

        if not (-180 <= longitude <= 180):
            raise ValueError()

        if not (0 < accuracy <= 100):
            raise ValueError()

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Invalid GPS coordinates or accuracy"
        }), 400

    return jsonify({
        "success": False,
        "location_received": True,
        "latitude": latitude,
        "longitude": longitude,
        "accuracy": accuracy,
        "message": (
            "GPS received. Server-side classroom verification "
            "must use trusted timetable classroom coordinates."
        )
    })
