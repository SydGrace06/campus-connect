from flask_wtf import FlaskForm
from wtforms.fields import PasswordField, SubmitField, EmailField, StringField, DateField, TimeField, SelectField
from wtforms.validators import InputRequired, Email, EqualTo, Length, ValidationError
from models import EventCategory, Account
from extensions import db


#Custom Validators
def startTimeValidator(self, field):
    if field.data and (field.data.minute % 5 != 0 or field.data.second != 0):
      raise ValidationError(
          "Select a time in 5-minute increments (:00, :05, :10, :15, etc).")

def validate_email(self, field):
    existing_user = db.session.scalar(
        db.select(Account).filter_by(email=field.data.lower().strip())
    )
    if existing_user:
        raise ValidationError(
            "An account with this email already exists."
        )

def validate_username(self, field):
    existing_user = db.session.scalar(
        db.select(Account).filter_by(username=field.data.strip())
    )
    if existing_user:
        raise ValidationError(
            "An account with this username already exists."
        )

class RegisterForm(FlaskForm):
    username = StringField("Username: ", validators=[InputRequired(), Length(min=3, max=32), validate_username])
    email = EmailField("Email: ", validators=[InputRequired(), Email(), validate_email])
    password = PasswordField("Password: ", 
        validators=[InputRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField("Confirm Password: ", 
        validators=[InputRequired(), EqualTo('password')])
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    email = EmailField("Email: ", validators=[InputRequired(), Email()])
    password = PasswordField("Password: ", 
        validators=[InputRequired(), Length(min=8, max=128)])
    submit = SubmitField("Login")

class AddEventForm(FlaskForm):
    title = StringField("Event Title: ", validators=[InputRequired(), Length(max=32)])
    category = SelectField("Category: ", 
                           choices=[(category.name, category.value)
                            for category in EventCategory], 
                            validators=[InputRequired()])
    date = DateField("Date: ", format="%Y-%m-%d", validators=[InputRequired()])
    time = TimeField("Start Time: ", format="%H:%M", validators=[InputRequired(), startTimeValidator])
    location = SelectField("Location: ", choices=[], validators=[InputRequired()])
    club = SelectField("Club: ", choices=[], validators=[InputRequired()])
    submit = SubmitField("Add Event")

class EditEventForm(FlaskForm):
    title = StringField("Event Title: ", validators=[InputRequired(), Length(max=32)])
    category = SelectField("Category: ", 
                            choices=[(category.name, category.value)
                            for category in EventCategory], 
                            validators=[InputRequired()])
    date = DateField("Date: ", format="%Y-%m-%d", validators=[InputRequired()])
    time = TimeField("Start Time: ", format="%H:%M", validators=[InputRequired(), startTimeValidator])
    location = SelectField("Location: ", choices=[], validators=[InputRequired()])
    club = SelectField("Club: ", choices=[], validators=[InputRequired()])
    submit = SubmitField("Complete")
    
class RSVPForm(FlaskForm):
    username = StringField("User Name: ", validators=[InputRequired()])
    submit = SubmitField("RSVP")

