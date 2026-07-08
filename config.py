import os


basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-change-later"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + os.path.join(basedir, "studymatch.db")
    ) #same url as before but made dynamic in case we use "instance folder" approach
    SQLALCHEMY_TRACK_MODIFICATIONS = False
