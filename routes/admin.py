from flask import Blueprint
from flask import render_template
from flask import redirect
from flask import url_for
from flask import flash
from flask import session
from flask import request
from database import db
from forms import AssignStaffForm
from utils import log_activity
from forms import TrekForm
from models import (
    User,
    Trek,
    Booking,
    StaffAssignment,
    Review,
    ActivityLog
)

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
        admin_name=session["full_name"],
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
        log_activity(
    session["user_id"],
    f"Added Trek: {trek.name}"
)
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
        log_activity(
    session["user_id"],
    f"Edited Trek: {trek.name}"
)
        flash("Trek updated successfully.", "success")

        return redirect(url_for("admin.view_treks"))

    return render_template(
        "edit_trek.html",
        form=form,
        trek=trek
    )


# -------------------------
# Delete Trek  (Issue 1 fix: save trek.name before delete)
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

    trek_name = trek.name

    db.session.delete(trek)
    db.session.commit()
    log_activity(
    session["user_id"],
    f"Deleted Trek: {trek_name}"
)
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

        existing = StaffAssignment.query.filter_by(
        staff_id=form.staff_id.data,
        trek_id=form.trek_id.data
        ).first()

        if existing:
            flash("This staff member is already assigned to this trek.", "warning")
            return redirect(url_for("admin.assign_staff"))

        assignment = StaffAssignment(
        staff_id=form.staff_id.data,
        trek_id=form.trek_id.data
    )

        db.session.add(assignment)
        db.session.commit()
        trek = Trek.query.get(form.trek_id.data)
        log_activity(
    session["user_id"],
    f"Assigned Staff to Trek: {trek.name}"
)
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

@admin_bp.route("/view-bookings")
def view_bookings():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    bookings = Booking.query.order_by(
        Booking.booking_date.desc()
    ).all()

    return render_template(
        "view_bookings.html",
        bookings=bookings
    )

@admin_bp.route("/cancel-booking/<int:booking_id>")
def cancel_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    booking = Booking.query.get_or_404(booking_id)

    if booking.booking_status == "Cancelled":
        flash("Booking is already cancelled.", "warning")
        return redirect(url_for("admin.view_bookings"))

    trek = booking.trek

    trek.available_slots += 1

    if trek.available_slots > 0:
        trek.status = "Open"

    booking.booking_status = "Cancelled"

    db.session.commit()
    log_activity(
    session["user_id"],
    f"Cancelled Booking: {trek.name}"
)
    flash("Booking cancelled successfully.", "success")

    return redirect(url_for("admin.view_bookings"))

@admin_bp.route("/view-reviews")
def view_reviews():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    reviews = Review.query.order_by(
        Review.created_at.desc()
    ).all()

    return render_template(
        "view_reviews.html",
        reviews=reviews
    )

@admin_bp.route("/activity-logs")
def view_activity_logs():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    activity_logs = ActivityLog.query.order_by(
        ActivityLog.timestamp.desc()
    ).all()

    return render_template(
        "view_activity_logs.html",
        activity_logs=activity_logs
    )

@admin_bp.route("/pending-staff")
def pending_staff():

    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    staff = User.query.filter_by(
        role="staff",
        approval_status="Pending"
    ).all()

    return render_template(
        "pending_staff.html",
        staff=staff
    )

@admin_bp.route("/approve-staff/<int:user_id>")
def approve_staff(user_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        return redirect(url_for("auth.login"))

    staff = User.query.get_or_404(user_id)

    staff.approval_status = "Approved"

    db.session.commit()

    log_activity(
        session["user_id"],
        f"Approved staff '{staff.full_name}'"
    )

    flash(
        "Staff approved successfully.",
        "success"
    )

    return redirect(url_for("admin.pending_staff"))

@admin_bp.route("/reject-staff/<int:user_id>")
def reject_staff(user_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session["role"] != "admin":
        return redirect(url_for("auth.login"))

    staff = User.query.get_or_404(user_id)

    db.session.delete(staff)

    db.session.commit()

    flash(
        "Staff request rejected.",
        "info"
    )

    return redirect(url_for("admin.pending_staff"))


# -------------------------
# Issue 4: Admin Search
# -------------------------

@admin_bp.route("/search")
def search():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    query = request.args.get("q", "").strip()

    treks = []
    users = []
    staff = []

    if query:
        treks = Trek.query.filter(
            (Trek.name.ilike(f"%{query}%")) |
            (Trek.id == query if query.isdigit() else Trek.id == -1)
        ).all()

        users = User.query.filter(
            User.role == "user"
        ).filter(
            (User.full_name.ilike(f"%{query}%")) |
            (User.id == query if query.isdigit() else User.id == -1)
        ).all()

        staff = User.query.filter(
            User.role == "staff"
        ).filter(
            (User.full_name.ilike(f"%{query}%")) |
            (User.id == query if query.isdigit() else User.id == -1)
        ).all()

    return render_template(
        "search_results.html",
        query=query,
        treks=treks,
        users=users,
        staff=staff
    )


# -------------------------
# Issue 5: Blacklist
# -------------------------

@admin_bp.route("/blacklist/<int:user_id>")
def blacklist_user(user_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    user = User.query.get_or_404(user_id)

    user.is_blacklisted = True

    db.session.commit()

    log_activity(
        session["user_id"],
        f"Blacklisted user: {user.full_name}"
    )

    flash(f"{user.full_name} has been blacklisted.", "success")

    if user.role == "staff":
        return redirect(url_for("admin.view_staff"))

    return redirect(url_for("admin.view_users"))


@admin_bp.route("/unblacklist/<int:user_id>")
def unblacklist_user(user_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    user = User.query.get_or_404(user_id)

    user.is_blacklisted = False

    db.session.commit()

    log_activity(
        session["user_id"],
        f"Unblacklisted user: {user.full_name}"
    )

    flash(f"{user.full_name} has been unblacklisted.", "success")

    if user.role == "staff":
        return redirect(url_for("admin.view_staff"))

    return redirect(url_for("admin.view_users"))


# -------------------------
# Issue 6: View Users
# -------------------------

@admin_bp.route("/view-users")
def view_users():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    users = User.query.filter_by(role="user").all()

    return render_template(
        "view_users.html",
        users=users
    )
