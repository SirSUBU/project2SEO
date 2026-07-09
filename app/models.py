from typing import Optional

import sqlalchemy as sa
import sqlalchemy.orm as so
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login

""" 
    potential writeonlymapped example:
    # Designed for collections that might contain many records
    courses: so.WriteOnlyMapped["Course"] = so.relationship(
        back_populates="student",
        cascade="all, delete-orphan",
    )
"""
class User(UserMixin, db.Model):
    __tablename__ = "students"

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    username: so.Mapped[str] = so.mapped_column(
        sa.String(64),
        index=True,
        unique=True,
    )
    email: so.Mapped[str] = so.mapped_column(
        sa.String(120),
        index=True,
        unique=True,
    )
    password_hash: so.Mapped[Optional[str]] = so.mapped_column(sa.String(256))
    school: so.Mapped[Optional[str]] = so.mapped_column(sa.String(120), index=True)
    major: so.Mapped[Optional[str]] = so.mapped_column(sa.String(120), index=True)
    study_style: so.Mapped[Optional[str]] = so.mapped_column(sa.String(120))
    calendar_email: so.Mapped[Optional[str]] = so.mapped_column(
        sa.String(120),
        unique=True,
    )

    courses: so.Mapped[list["Course"]] = so.relationship(
        back_populates="student",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method="pbkdf2:sha256")

    def check_password(self, password):
        return bool(self.password_hash) and check_password_hash(
            self.password_hash,
            password,
        )

    def __repr__(self):
        return "<User {}>".format(self.username)

#NOTE: applied premade constraints based on UML diagram
#check "table_args" for example

class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (
        sa.UniqueConstraint(
            "student_id",
            "course_name",
            name="uq_course_student_name",
        ),
    )

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    student_id: so.Mapped[int] = so.mapped_column(
        sa.ForeignKey("students.id", ondelete="CASCADE"),
        index=True,
    )
    course_name: so.Mapped[str] = so.mapped_column(sa.String(120), index=True)

    student: so.Mapped[User] = so.relationship(back_populates="courses")

    def __repr__(self):
        return "<Course {}>".format(self.course_name)


class Match(db.Model):
    __tablename__ = "matches"
    __table_args__ = (
        sa.CheckConstraint(
            "student_id < matched_student_id",
            name="ck_match_ordered_students",
        ),
        sa.CheckConstraint(
            "match_score >= 0 AND match_score <= 100",
            name="ck_match_score_range",
        ),
        sa.UniqueConstraint(
            "student_id",
            "matched_student_id",
            name="uq_match_student_pair",
        ),
    )

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    student_id: so.Mapped[int] = so.mapped_column(
        sa.ForeignKey("students.id", ondelete="CASCADE"),
        index=True,
    )
    matched_student_id: so.Mapped[int] = so.mapped_column(
        sa.ForeignKey("students.id", ondelete="CASCADE"),
        index=True,
    )
    match_score: so.Mapped[int] = so.mapped_column()
    saved: so.Mapped[bool] = so.mapped_column(default=False)

    student: so.Mapped[User] = so.relationship(foreign_keys=[student_id])
    matched_student: so.Mapped[User] = so.relationship(
        foreign_keys=[matched_student_id],
    )

    def __repr__(self):
        return "<Match {} and {}>".format(
            self.student_id,
            self.matched_student_id,
        )


class StudySession(db.Model):
    __tablename__ = "study_sessions"
    __table_args__ = (
        sa.CheckConstraint(
            "student_id != matched_student_id",
            name="ck_session_different_students",
        ),
    )

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    student_id: so.Mapped[int] = so.mapped_column(
        sa.ForeignKey("students.id", ondelete="CASCADE"),
        index=True,
    )
    matched_student_id: so.Mapped[int] = so.mapped_column(
        sa.ForeignKey("students.id", ondelete="CASCADE"),
        index=True,
    )
    suggested_time: so.Mapped[str] = so.mapped_column(sa.String(80))
    #make topic optional
    topic: so.Mapped[Optional[str]] = so.mapped_column(sa.String(120))

    student: so.Mapped[User] = so.relationship(foreign_keys=[student_id])

    #maybe so.WriteOnlyMapped BUT students expected few-medium matches
    matched_student: so.Mapped[User] = so.relationship(
        foreign_keys=[matched_student_id],
    )

    def __repr__(self):
        return "<StudySession {}>".format(self.id)


@login.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))