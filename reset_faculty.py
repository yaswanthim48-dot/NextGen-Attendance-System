from getpass import getpass
from app import app
from models import User
from extensions import db

with app.app_context():
    email = input('Enter faculty email: ').strip().lower()
    faculty = User.query.filter_by(email=email, role='faculty').first()
    if not faculty:
        print('Faculty account not found. Check the email.')
    else:
        password = getpass('Enter new password: ')
        confirm = getpass('Confirm new password: ')
        if len(password) < 8:
            print('Password must be at least 8 characters.')
        elif password != confirm:
            print('Passwords do not match.')
        else:
            faculty.set_password(password)
            db.session.commit()
            print('Faculty password reset successfully!')
