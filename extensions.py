
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS


# Database
db = SQLAlchemy()


# Login management
login_manager = LoginManager()

login_manager.login_view = "auth.login"
login_manager.login_message = "Please login to continue."
login_manager.login_message_category = "warning"


# Load logged-in user from database
@login_manager.user_loader
def load_user(user_id):
    from models import User

    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


# Cross-Origin Resource Sharing
cors = CORS()
