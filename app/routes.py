from flask import flash, redirect, render_template, url_for, request
from flask_login import login_user, logout_user, login_required, current_user

from app import app, db
from app.models import User
from app.forms import (
    RegistrationForm,
    LoginForm,
    ProfileForm,
    CourseForm,
    StudySessionForm,
)
from app.database import (
    add_course,
    add_study_session,
    get_saved_matches,
    get_student_courses,
    get_study_sessions,
    update_student,
)
from app.matching import (
    find_match_candidates,
    save_match_candidate,
)
from app.calendar_helper import check_availability
from app.helpers.spotify_helper import get_study_playlists


def _other_student(match):
    if match.student_id == current_user.id:
        return match.matched_student
    return match.student


def _saved_match_rows():
    rows = []
    for match in get_saved_matches(current_user.id):
        rows.append({"match": match, "student": _other_student(match)})
    return rows


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        username = form.username.data.strip()
        if User.query.filter_by(email=email).first():
            flash("Email already registered.")
            return redirect(url_for("register"))
        if User.query.filter_by(username=username).first():
            flash("Username already registered.")
            return redirect(url_for("register"))

        user = User(username=username, email=email)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Account created. Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.")
        return redirect(url_for("login"))

    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    playlists = get_study_playlists()
    courses = get_student_courses(current_user.id)
    saved = get_saved_matches(current_user.id)
    sessions = get_study_sessions(current_user.id)
    return render_template(
        "dashboard.html",
        playlists=playlists,
        courses=courses,
        saved_matches=saved,
        study_sessions=sessions,
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        update_student(
            current_user.id,
            school=form.school.data,
            major=form.major.data,
            study_style=form.study_style.data,
            calendar_email=form.calendar_email.data,
        )
        flash("Profile updated.")
        return redirect(url_for("profile"))
    return render_template("profile.html", form=form)


@app.route("/courses", methods=["GET", "POST"])
@login_required
def courses():
    form = CourseForm()
    if form.validate_on_submit():
        add_course(current_user.id, form.course_name.data)
        flash("Course added.")
        return redirect(url_for("courses"))
    student_courses = get_student_courses(current_user.id)
    return render_template("courses.html", form=form, courses=student_courses)


@app.route("/matches")
@login_required
def matches():
    candidates = find_match_candidates(current_user.id, limit=10)
    return render_template("matches.html", candidates=candidates)


@app.route("/matches/save/<int:student_id>", methods=["POST"])
@login_required
def save_match(student_id):
    try:
        save_match_candidate(current_user.id, student_id)
        flash("Match saved.")
    except ValueError as error:
        flash(str(error))
    return redirect(url_for("matches"))


@app.route("/saved-matches")
@login_required
def saved_matches():
    return render_template("saved_matches.html", rows=_saved_match_rows())


@app.route("/study-sessions", methods=["GET", "POST"])
@login_required
def study_sessions():
    form = StudySessionForm()
    if form.validate_on_submit():
        try:
            add_study_session(
                current_user.id,
                form.matched_student_id.data,
                form.suggested_time.data,
                form.topic.data,
            )
            flash("Study session added.")
            return redirect(url_for("study_sessions"))
        except ValueError as error:
            flash(str(error))
    sessions = get_study_sessions(current_user.id)
    return render_template(
        "study_sessions.html",
        form=form,
        sessions=sessions,
        saved_match_rows=_saved_match_rows(),
    )


@app.route("/calendar")
@login_required
def calendar():
    result = check_availability()
    return render_template("calendar.html", result=result)


@app.route("/resources")
@login_required
def resources():
    playlists = get_study_playlists()
    return render_template("resources.html", playlists=playlists)


@app.route("/study-pods")
@login_required
def study_pods_page():
    courses = get_student_courses(current_user.id)
    rows = _saved_match_rows()
    return render_template("study_pods.html", courses=courses, rows=rows)


@app.route("/chat")
@login_required
def chat_page():
    rows = _saved_match_rows()
    return render_template("chat.html", rows=rows)


from app.helpers.gemini_helper import generate_help_questions

@app.route("/ask-help", methods=["GET", "POST"])
@login_required
def ask_help():
    questions = None
    topic = ""
    if request.method == "POST":
        topic = request.form.get("topic", "").strip()
        course = request.form.get("course", "").strip()
        if topic:
            questions = generate_help_questions(topic, course)
    return render_template("ask_help.html", questions=questions, topic=topic)
