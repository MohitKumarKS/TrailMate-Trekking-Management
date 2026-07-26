from flask import Blueprint
from flask import render_template
from flask import redirect
from flask import url_for
from flask import flash
from flask import session
from flask import request
from models import StaffAssignment
from database import db
from models import Trek
from models import User
from models import Booking
from forms import AssignStaffForm
from forms import TrekForm

admin_bp = Blueprint(
    "admin",
    __name__
)


# -------------------------
# Admin Dashboard
# -------------------------

@admin_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    total_treks = Trek.query.count()
    total_users = User.query.filter(User.role != "admin").count()
    total_bookings = Booking.query.count()

    return render_template(
        "admin_dashboard.html",
        admin_name=session["name"],
        total_treks=total_treks,
        total_users=total_users,
        total_bookings=total_bookings
    )


# -------------------------
# Add Trek
# -------------------------

@admin_bp.route("/add_trek", methods=["GET", "POST"])
def add_trek():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    form = TrekForm()

    if form.validate_on_submit():

        trek = Trek(
            name=form.name.data,
            location=form.location.data,
            difficulty=form.difficulty.data,
            duration=form.duration.data,
            capacity=form.capacity.data,
            available_slots=form.available_slots.data,
            description=form.description.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            status="Open"
        )

        db.session.add(trek)
        db.session.commit()

        flash("Trek added successfully.", "success")

        return redirect(url_for("admin.view_treks"))

    return render_template(
        "add_trek.html",
        form=form
    )


# -------------------------
# View Treks
# -------------------------

@admin_bp.route("/view_treks")
def view_treks():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    treks = Trek.query.order_by(Trek.id).all()

    return render_template(
        "view_treks.html",
        treks=treks
    )


# -------------------------
# Edit Trek
# -------------------------

@admin_bp.route("/edit_trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    trek = Trek.query.get_or_404(trek_id)

    form = TrekForm(obj=trek)

    if form.validate_on_submit():

        trek.name = form.name.data
        trek.location = form.location.data
        trek.difficulty = form.difficulty.data
        trek.duration = form.duration.data
        trek.capacity = form.capacity.data
        trek.available_slots = form.available_slots.data
        trek.description = form.description.data
        trek.start_date = form.start_date.data
        trek.end_date = form.end_date.data

        db.session.commit()

        flash("Trek updated successfully.", "success")

        return redirect(url_for("admin.view_treks"))

    return render_template(
        "edit_trek.html",
        form=form,
        trek=trek
    )


# -------------------------
# Delete Trek
# -------------------------

@admin_bp.route("/delete_trek/<int:trek_id>")
def delete_trek(trek_id):

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    trek = Trek.query.get_or_404(trek_id)

    db.session.delete(trek)
    db.session.commit()

    flash("Trek deleted successfully.", "success")

    return redirect(url_for("admin.view_treks"))

# -------------------------
# View Staff
# -------------------------

@admin_bp.route("/view_staff")
def view_staff():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    staff_members = User.query.filter_by(role="staff").all()

    return render_template(
        "view_staff.html",
        staff_members=staff_members
    )


# -------------------------
# Assign Staff
# -------------------------

@admin_bp.route("/assign_staff", methods=["GET", "POST"])
def assign_staff():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    form = AssignStaffForm()

    form.staff_id.choices = [
        (staff.id, staff.full_name)
        for staff in User.query.filter_by(role="staff").all()
    ]

    form.trek_id.choices = [
        (trek.id, trek.name)
        for trek in Trek.query.all()
    ]

    if form.validate_on_submit():

        assignment = StaffAssignment(
            staff_id=form.staff_id.data,
            trek_id=form.trek_id.data
        )

        db.session.add(assignment)
        db.session.commit()

        flash("Staff assigned successfully.", "success")

        return redirect(url_for("admin.view_assignments"))

    return render_template(
        "assign_staff.html",
        form=form
    )


# -------------------------
# View Assignments
# -------------------------

@admin_bp.route("/view_assignments")
def view_assignments():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    assignments = StaffAssignment.query.all()

    return render_template(
        "view_assignments.html",
        assignments=assignments
    )