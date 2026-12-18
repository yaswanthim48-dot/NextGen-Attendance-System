
from flask import Blueprint, request, jsonify, render_template

from extensions import db
from models import User


registration_bp = Blueprint(
    "registration",
    __name__,
    url_prefix="/registration"
)


# Student registration page
@registration_bp.route("/", methods=["GET"])
def registration_page():
    return render_template("register.html")


# Student registration API
@registration_bp.route("/student", methods=["POST"])
def student_registration():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    roll_number = str(data.get("roll_number", "")).strip()
    department = str(data.get("department", "")).strip()
    year = str(data.get("year", "")).strip()
    section = str(data.get("section", "")).strip()

    if not all([
        name,
        email,
        password,
        roll_number,
        department,
        year,
        section
    ]):
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    if "@" not in email:
        return jsonify({
            "success": False,
            "message": "Enter a valid email address."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 8 characters."
        }), 400

    existing_email = User.query.filter_by(
        email=email
    ).first()

    if existing_email:
        return jsonify({
            "success": False,
            "message": "Email already registered."
        }), 409

    existing_roll = User.query.filter_by(
        roll_number=roll_number
    ).first()

    if existing_roll:
        return jsonify({
            "success": False,
            "message": "Roll number already registered."
        }), 409

    student = User(
        name=name,
        email=email,
        role="student",
        roll_number=roll_number,
        department=department,
        year=year,
        section=section
    )

    student.set_password(password)

    try:
        db.session.add(student)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Registration failed. Please try again."
        }), 500

    return jsonify({
        "success": True,
        "message": "Student registered successfully.",
        "student_id": student.id
    }), 201
