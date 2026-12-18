
from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user

from face import save_face, verify_face

face_bp = Blueprint("face", __name__, url_prefix="/face")


# Face Enrollment Page
@face_bp.route("/enroll-page", methods=["GET"])
@login_required
def enroll_page():

    if not current_user.is_authenticated:
        return "Please login first", 401

    if current_user.role != "student":
        return (
            f"Student account required. "
            f"Current account role: {current_user.role}",
            403
        )

    return render_template("face_enrollment.html")


# Face Registration
@face_bp.route("/register", methods=["POST"])
@login_required
def register_face():

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Student account required."
        }), 403

    if request.form.get("consent") != "yes":
        return jsonify({
            "success": False,
            "message": "Please provide consent."
        }), 400

    image = request.files.get("image")

    if not image:
        return jsonify({
            "success": False,
            "message": "No image received."
        }), 400

    if image.mimetype not in ("image/jpeg", "image/png"):
        return jsonify({
            "success": False,
            "message": "Upload JPG or PNG image."
        }), 400

    image_bytes = image.read(5 * 1024 * 1024 + 1)

    if len(image_bytes) > 5 * 1024 * 1024:
        return jsonify({
            "success": False,
            "message": "Image must be below 5 MB."
        }), 400

    if not save_face(current_user.id, image_bytes):
        return jsonify({
            "success": False,
            "message": "Face not detected. Try again."
        }), 400

    return jsonify({
        "success": True,
        "message": "Face image enrolled successfully."
    }), 201


# Face Verification
@face_bp.route("/verify", methods=["POST"])
@login_required
def verify_registered_face():

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "message": "Student account required."
        }), 403

    image = request.files.get("image")

    if not image:
        return jsonify({
            "success": False,
            "message": "No image received."
        }), 400

    if image.mimetype not in ("image/jpeg", "image/png"):
        return jsonify({
            "success": False,
            "message": "Upload JPG or PNG image."
        }), 400

    image_bytes = image.read(5 * 1024 * 1024 + 1)

    if len(image_bytes) > 5 * 1024 * 1024:
        return jsonify({
            "success": False,
            "message": "Image must be below 5 MB."
        }), 400

    verified = verify_face(current_user.id, image_bytes)

    return jsonify({
        "success": True,
        "face_match": verified,
        "message": (
            "Demo image similarity passed."
            if verified else "Face image similarity failed."
        )
    })
