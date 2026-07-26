from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
from database import db
from models import ActivityLog


def log_activity(user_id, action):

    activity = ActivityLog(
        user_id=user_id,
        action=action
    )

    db.session.add(activity)
    db.session.commit()

def hash_password(password):
    return generate_password_hash(password)


def verify_password(password, hashed_password):
    return check_password_hash(hashed_password, password)