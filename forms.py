from flask_wtf import FlaskForm
from wtforms import PasswordField
from wtforms import StringField
from wtforms import SubmitField
from wtforms.validators import EqualTo
from wtforms.validators import DataRequired
from wtforms.validators import Email,NumberRange
from wtforms.validators import Length
from wtforms import StringField, IntegerField, TextAreaField
from wtforms import SelectField, DateField
from wtforms.validators import DataRequired
from wtforms import SelectField
from wtforms import (
    IntegerField,
    TextAreaField
)
class LoginForm(FlaskForm):

    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=6)
        ]
    )

    submit = SubmitField("Login")
class UserRegistrationForm(FlaskForm):

    full_name = StringField(
        "Full Name",
        validators=[
            DataRequired(),
            Length(min=3, max=100)
        ]
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    phone = StringField(
        "Phone Number",
        validators=[
            DataRequired(),
            Length(min=10, max=15)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=6)
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Passwords must match."
            )
        ]
    )
    role = SelectField(
    "Register As",
    choices=[
        ("user", "User"),
        ("staff", "Trek Staff")
    ]
)

    submit = SubmitField("Register")
class StaffRegistrationForm(UserRegistrationForm):

    submit = SubmitField("Register as Staff")
class TrekForm(FlaskForm):

    name = StringField(
        "Trek Name",
        validators=[DataRequired()]
    )

    location = StringField(
        "Location",
        validators=[DataRequired()]
    )

    difficulty = SelectField(
        "Difficulty",
        choices=[
            ("Easy", "Easy"),
            ("Moderate", "Moderate"),
            ("Hard", "Hard")
        ]
    )

    duration = IntegerField(
        "Duration (Days)",
        validators=[DataRequired()]
    )

    capacity = IntegerField(
        "Capacity",
        validators=[DataRequired()]
    )

    available_slots = IntegerField(
        "Available Slots",
        validators=[DataRequired()]
    )
    

    start_date = DateField(
        "Start Date",
        validators=[DataRequired()]
    )

    end_date = DateField(
        "End Date",
        validators=[DataRequired()]
    )

    description = TextAreaField(
        "Description"
    )

    submit = SubmitField("Add Trek")
class AssignStaffForm(FlaskForm):

    staff_id = SelectField(
        "Staff",
        coerce=int
    )

    trek_id = SelectField(
        "Trek",
        coerce=int
    )

    submit = SubmitField(
        "Assign Staff"
    )
class ReviewForm(FlaskForm):

    rating = IntegerField(
        "Rating",
        validators=[
            DataRequired(),
            NumberRange(min=1, max=5)
        ]
    )

    comment = TextAreaField(
        "Comment",
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField(
        "Submit Review"
    )
class StaffTrekUpdateForm(FlaskForm):

    available_slots = IntegerField(
        "Available Slots",
        validators=[DataRequired()]
    )

    status = SelectField(
        "Status",
        choices=[
            ("Open", "Open"),
            ("Closed", "Closed"),
            ("Completed", "Completed")
        ]
    )

    submit = SubmitField("Update")