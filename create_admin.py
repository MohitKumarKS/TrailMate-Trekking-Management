from models import User
from database import db

from utils import hash_password


def create_admin():

    admin = User.query.filter_by(
        role="admin"
    ).first()

    if admin:
        return

    admin = User(
        full_name="System Administrator",
        email="admin@trailmate.com",
        password=hash_password("Admin@123"),
        phone="9999999999",
        role="admin",
        approval_status="Approved",
        is_blacklisted=False
    )

    db.session.add(admin)
    db.session.commit()

    print("Default admin created.")