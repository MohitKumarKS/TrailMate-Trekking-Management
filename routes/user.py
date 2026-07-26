from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    session
)
from utils import log_activity
from models import (
    Trek,
    Booking,
    Review
)

from forms import ReviewForm

from database import db

from models import (
    Trek,
    Booking
)

user_bp = Blueprint(
    "user",
    __name__
)


@user_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template(
        "user_dashboard.html",
        user_name=session["full_name"]
    )
@user_bp.route("/treks")
def view_treks():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    treks = Trek.query.filter_by(status="Open").all()

    return render_template(
        "view_available_treks.html",
        treks=treks
    )
@user_bp.route("/book/<int:trek_id>")
def book_trek(trek_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    trek = Trek.query.get_or_404(trek_id)

    if trek.status != "Open":
        flash("This trek is not open for booking.", "danger")
        return redirect(url_for("user.view_treks"))

    if trek.available_slots <= 0:
        flash("No slots available.", "danger")
        return redirect(url_for("user.view_treks"))

    existing = Booking.query.filter_by(
        user_id=session["user_id"],
        trek_id=trek.id
    ).first()

    if existing:
        flash("You have already booked this trek.", "warning")
        return redirect(url_for("user.view_treks"))

    booking = Booking(
        user_id=session["user_id"],
        trek_id=trek.id
    )

    db.session.add(booking)

    trek.available_slots -= 1

    if trek.available_slots == 0:
        trek.status = "Full"

    db.session.commit()
    log_activity(
    session["user_id"],
    f"Booked Trek: {trek.name}"
)
    flash("Trek booked successfully.", "success")

    return redirect(url_for("user.my_bookings"))
@user_bp.route("/my-bookings")
def my_bookings():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    bookings = Booking.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template(
        "my_bookings.html",
        bookings=bookings
    )
@user_bp.route("/cancel-booking/<int:booking_id>")
def cancel_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != session["user_id"]:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("user.my_bookings"))
    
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

    return redirect(url_for("user.my_bookings"))
@user_bp.route("/review/<int:trek_id>", methods=["GET", "POST"])
def add_review(trek_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    trek = Trek.query.get_or_404(trek_id)

    booking = Booking.query.filter_by(
        user_id=session["user_id"],
        trek_id=trek.id,
        booking_status="Booked"
    ).first()

    if not booking:
        flash("You can review only booked treks.", "warning")
        return redirect(url_for("user.my_bookings"))

    existing_review = Review.query.filter_by(
        user_id=session["user_id"],
        trek_id=trek.id
    ).first()

    if existing_review:
        flash("You have already reviewed this trek.", "warning")
        return redirect(url_for("user.my_reviews"))

    form = ReviewForm()

    if form.validate_on_submit():

        review = Review(
            user_id=session["user_id"],
            trek_id=trek.id,
            rating=form.rating.data,
            comment=form.comment.data
        )

        db.session.add(review)
        db.session.commit()
        log_activity(
    session["user_id"],
    f"Reviewed Trek: {trek.name}"
)
        flash("Review submitted successfully.", "success")

        return redirect(url_for("user.my_reviews"))

    return render_template(
        "add_review.html",
        form=form,
        trek=trek
    )
@user_bp.route("/my-reviews")
def my_reviews():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    reviews = Review.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Review.created_at.desc()
    ).all()

    return render_template(
        "my_reviews.html",
        reviews=reviews
    )   