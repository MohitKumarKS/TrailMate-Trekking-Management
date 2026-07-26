from flask import Blueprint
from flask import session
from flask import redirect
from flask import url_for
from flask import flash

user_bp = Blueprint(
    "user",
    __name__
)


@user_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "user":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    return f"""
    <h1>User Dashboard</h1>
    <h3>Welcome {session['name']}</h3>
    <a href="{url_for('auth.logout')}">Logout</a>
    """