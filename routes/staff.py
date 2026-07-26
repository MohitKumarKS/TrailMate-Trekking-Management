from flask import Blueprint
from flask import session
from flask import redirect
from flask import url_for
from flask import flash

staff_bp = Blueprint(
    "staff",
    __name__
)


@staff_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "staff":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    return f"""
    <h1>Staff Dashboard</h1>
    <h3>Welcome {session['full_name']}</h3>
    <a href="{url_for('auth.logout')}">Logout</a>
    """