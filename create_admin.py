
from getpass import getpass

from app import app
from models import User
from extensions import db


def create_admin():

    print("\n===== AttendAI Admin Setup =====\n")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    password = getpass("Create admin password: ")
    confirm_password = getpass("Confirm password: ")

    if not name or not email:
        print("Name and email are required.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with app.app_context():

        existing_admin = User.query.filter_by(
            role="admin"
        ).first()

        if existing_admin:
            print("An admin account already exists.")
            return

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            print("This email is already registered.")
            return

        admin = User(
            name=name,
            email=email,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("\nAdmin account created successfully!")


if __name__ == "__main__":
    create_admin()
