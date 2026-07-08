from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user,
    login_required, current_user
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-change-later"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///studymatch.db"
db = SQLAlchemy(app)


login_manager = LoginManager(app)
login_manager.login_view = "login"


@app.route("/")
def home():
    return "StudyMatch is running"
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
