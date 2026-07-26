from flask import Blueprint
from flask import render_template

auth_bp = Blueprint(
    "auth",
    __name__
)


@auth_bp.route("/")
def home():
    return render_template("login.html")