from flask import Blueprint
from flask import session
from flask import redirect
from flask import url_for
from flask import flash
from flask import render_template

from database import db
from models import Trek, StaffAssignment, Booking
from forms import StaffTrekUpdateForm
from utils import log_activity

staff_bp = Blueprint(
    "staff",
    __name__
)


# -------------------------
# Staff Dashboard
# -------------------------

@staff_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "staff":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    return render_template("staff_dashboard.html")


# -------------------------
# View Assigned Treks
# -------------------------

@staff_bp.route("/assigned-treks")
def view_assigned_treks():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "staff":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    assignments = StaffAssignment.query.filter_by(
        staff_id=session["user_id"]
    ).all()

    return render_template(
        "staff_assigned_treks.html",
        assignments=assignments
    )


# -------------------------
# Update Trek
# -------------------------

@staff_bp.route("/edit-trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "staff":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    assignment = StaffAssignment.query.filter_by(
        staff_id=session["user_id"],
        trek_id=trek_id
    ).first()

    if not assignment:
        flash("You are not assigned to this trek.", "danger")
        return redirect(url_for("staff.view_assigned_treks"))

    trek = Trek.query.get_or_404(trek_id)

    form = StaffTrekUpdateForm()

    if form.validate_on_submit():

        trek.available_slots = form.available_slots.data
        trek.status = form.status.data

        db.session.commit()

        log_activity(
            session["user_id"],
            f"Updated Trek: {trek.name}"
        )

        flash(
            "Trek updated successfully.",
            "success"
        )

        return redirect(url_for("staff.view_assigned_treks"))

    form.available_slots.data = trek.available_slots
    form.status.data = trek.status

    return render_template(
        "staff_edit_trek.html",
        form=form,
        trek=trek
    )


# -------------------------
# Issue 7: Participant List
# -------------------------

@staff_bp.route("/participants/<int:trek_id>")
def view_participants(trek_id):

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "staff":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    assignment = StaffAssignment.query.filter_by(
        staff_id=session["user_id"],
        trek_id=trek_id
    ).first()

    if not assignment:
        flash("You are not assigned to this trek.", "danger")
        return redirect(url_for("staff.view_assigned_treks"))

    trek = Trek.query.get_or_404(trek_id)

    bookings = Booking.query.filter_by(trek_id=trek_id).all()

    return render_template(
        "staff_participants.html",
        trek=trek,
        bookings=bookings
    )
