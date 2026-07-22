from flask import render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db
from app.models import User
from app.forms import RegistrationForm, LoginForm
from app.helpers.gemini_helper import generate_study_invite
from app.helpers.youtube_helper import search_youtube
from app.helpers.spotify_helper import get_study_playlists
from flask import request
from app.helpers.wikipedia_helper import search_wikipedia



@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        # reject duplicate email
        if User.query.filter_by(email=form.email.data).first():
            flash("Email already registered.")
            return redirect(url_for("register"))

        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)   # his helper method
        db.session.add(user)
        db.session.commit()
        flash("Account created. Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)



@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):   # his helper method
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
    return render_template("dashboard.html", playlists=playlists)


@app.route("/wiki", methods=["GET", "POST"])
@login_required
def wiki():
  article = None

  if request.method == "POST":

    topic = request.form["topic"]
    
    article = search_wikipedia(topic)

  return render_template(
    "wiki.html",
    article=article
  )