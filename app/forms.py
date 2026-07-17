from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional


class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=64)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    confirm = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Register")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


class ProfileForm(FlaskForm):
    school = StringField("School", validators=[Optional(), Length(max=120)])
    major = StringField("Major", validators=[Optional(), Length(max=120)])
    study_style = StringField("Study Style", validators=[Optional(), Length(max=120)])
    calendar_email = StringField("Calendar Email", validators=[Optional(), Email()])
    submit = SubmitField("Save Profile")


class CourseForm(FlaskForm):
    course_name = StringField("Course Name", validators=[DataRequired(), Length(max=120)])
    submit = SubmitField("Add Course")


class StudySessionForm(FlaskForm):
    matched_student_id = IntegerField("Matched Student ID", validators=[DataRequired()])
    suggested_time = StringField("Suggested Time", validators=[DataRequired(), Length(max=80)])
    topic = StringField("Topic", validators=[Optional(), Length(max=120)])
    submit = SubmitField("Add Session")
