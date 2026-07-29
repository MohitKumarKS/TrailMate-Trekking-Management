from flask import Blueprint
from flask import flash
from flask import redirect
from flask import render_template
from flask import url_for
from forms import LoginForm
from flask import session
from utils import log_activity
from utils import verify_password
from database import db
from forms import UserRegistrationForm
from models import User
from utils import hash_password

auth_bp = Blueprint(
    "auth",
    __name__
)


@auth_bp.route("/")
def home():
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    form = UserRegistrationForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:
            flash(
                "Email already registered.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        user = User(
            full_name=form.full_name.data,
            email=form.email.data,
            phone=form.phone.data,
            password=hash_password(form.password.data),
            role=form.role.data,
            approval_status=(
                "Pending"
                if form.role.data == "staff"
                else "Approved"
            )
        )

        db.session.add(user)
        db.session.commit()

        log_activity(
            user.id,
            f"Registered as {form.role.data.capitalize()}"
        )

        if form.role.data == "staff":
            flash(
                "Registration successful. Please wait for admin approval before logging in.",
                "success"
            )
        else:
            flash(
                "Registration successful. Please login.",
                "success"
            )

        return redirect(url_for("auth.login"))

    return render_template(
        "register.html",
        form=form
    )

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user is None:
            flash(
                "Invalid email or password.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        if not verify_password(
            form.password.data,
            user.password
        ):
            flash(
                "Invalid email or password.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        if user.is_blacklisted:
            flash(
                "Your account has been blocked.",
                "danger"
            )
            return redirect(url_for("auth.login"))

        if (
            user.role == "staff"
            and user.approval_status != "Approved"
        ):
            flash(
                "Waiting for admin approval.",
                "warning"
            )
            return redirect(url_for("auth.login"))

        session["user_id"] = user.id
        session["role"] = user.role
        session["full_name"] = user.full_name
        log_activity(
    user.id,
    "Logged In"
)
        flash(
            "Login Successful.",
            "success"
        )

        if user.role == "admin":
            return redirect(url_for("admin.dashboard"))

        if user.role == "staff":
            return redirect(url_for("staff.dashboard"))

        return redirect(url_for("user.dashboard"))

    return render_template(
        "login.html",
        form=form
    )
@auth_bp.route("/logout")
def logout():
    log_activity(
    session["user_id"],
    "Logged Out"
)

    session.clear()

    flash("Logged out successfully.", "success")

    return redirect(url_for("auth.login"))