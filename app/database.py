import sqlalchemy as sa

from app import db
from app.models import Course, Match, StudySession, User


def create_database():
    """Create all database tables."""
    db.create_all()


def reset_database():
    """Drop and recreate all tables for testing or demo setup."""
    db.drop_all()
    db.create_all()


def _commit():
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def _get_student_or_error(student_id):
    student = db.session.get(User, student_id)
    if student is None:
        raise ValueError("Student ID {} does not exist.".format(student_id))
    return student


def add_student(
    username,
    email,
    password,
    school=None,
    major=None,
    study_style=None,
    calendar_email=None,
):
    """Add one student account and profile."""
    student = User(
        username=username.strip(),
        email=email.strip().lower(),
        school=school.strip() if school else None,
        major=major.strip() if major else None,
        study_style=study_style.strip() if study_style else None,
        calendar_email=calendar_email.strip().lower() if calendar_email else None,
    )
    student.set_password(password)
    db.session.add(student)
    _commit()
    return student


def get_student(student_id):
    """Query one student by ID."""
    return db.session.get(User, student_id)


def get_all_students():
    """Query all students."""
    query = sa.select(User).order_by(User.username)
    return list(db.session.scalars(query))


def update_student(
    student_id,
    school=None,
    major=None,
    study_style=None,
    calendar_email=None,
):
    """Update one student profile."""
    student = _get_student_or_error(student_id)

    if school is not None:
        student.school = school.strip()
    if major is not None:
        student.major = major.strip()
    if study_style is not None:
        student.study_style = study_style.strip()
    if calendar_email is not None:
        student.calendar_email = calendar_email.strip().lower()

    _commit()
    return student


def add_course(student_id, course_name):
    """Add a course for one student."""
    _get_student_or_error(student_id)
    course_name = course_name.strip()

    query = sa.select(Course).where(
        Course.student_id == student_id,
        sa.func.lower(Course.course_name) == course_name.lower(),
    )
    course = db.session.scalar(query)

    if course is None:
        course = Course(student_id=student_id, course_name=course_name)
        db.session.add(course)
        _commit()

    return course


def get_student_courses(student_id):
    """Query courses for one student."""
    query = (
        sa.select(Course)
        .where(Course.student_id == student_id)
        .order_by(Course.course_name)
    )
    return list(db.session.scalars(query))


def find_students_by_school(school):
    """Query students by school without case sensitivity."""
    query = (
        sa.select(User)
        .where(sa.func.lower(User.school) == school.strip().lower())
        .order_by(User.username)
    )
    return list(db.session.scalars(query))


def find_students_by_major(major):
    """Query students by major without case sensitivity."""
    query = (
        sa.select(User)
        .where(sa.func.lower(User.major) == major.strip().lower())
        .order_by(User.username)
    )
    return list(db.session.scalars(query))


def find_students_by_course(course_name):
    """Query students by course name without case sensitivity."""
    query = (
        sa.select(User)
        .join(Course)
        .where(sa.func.lower(Course.course_name) == course_name.strip().lower())
        .distinct()
        .order_by(User.username)
    )
    return list(db.session.scalars(query))


def add_match(student_id, matched_student_id, match_score, saved=False):
    """Add or update a match between two students."""
    if student_id == matched_student_id:
        raise ValueError("A student cannot match with themselves.")
    if not 0 <= match_score <= 100:
        raise ValueError("Match score must be between 0 and 100.")

    _get_student_or_error(student_id)
    _get_student_or_error(matched_student_id)
    first_id, second_id = sorted((student_id, matched_student_id))

    query = sa.select(Match).where(
        Match.student_id == first_id,
        Match.matched_student_id == second_id,
    )
    match = db.session.scalar(query)

    if match is None:
        match = Match(
            student_id=first_id,
            matched_student_id=second_id,
            match_score=match_score,
            saved=saved,
        )
        db.session.add(match)
    else:
        match.match_score = match_score
        match.saved = match.saved or saved

    _commit()
    return match


def save_match(match_id):
    """Mark a match as saved."""
    match = db.session.get(Match, match_id)
    if match is None:
        raise ValueError("Match ID {} does not exist.".format(match_id))

    match.saved = True
    _commit()
    return match


def get_saved_matches(student_id):
    """Query saved matches for one student."""
    query = (
        sa.select(Match)
        .where(
            sa.or_(
                Match.student_id == student_id,
                Match.matched_student_id == student_id,
            ),
            Match.saved.is_(True),
        )
        .order_by(Match.match_score.desc())
    )
    return list(db.session.scalars(query))


def add_study_session(
    student_id,
    matched_student_id,
    suggested_time,
    topic=None,
):
    """Add a study session."""
    if student_id == matched_student_id:
        raise ValueError("A study session requires two different students.")

    _get_student_or_error(student_id)
    _get_student_or_error(matched_student_id)

    study_session = StudySession(
        student_id=student_id,
        matched_student_id=matched_student_id,
        suggested_time=suggested_time.strip(),
        topic=topic.strip() if topic else None,
    )
    db.session.add(study_session)
    _commit()
    return study_session


def get_study_sessions(student_id):
    """Query sessions where the student is either participant."""
    query = (
        sa.select(StudySession)
        .where(
            sa.or_(
                StudySession.student_id == student_id,
                StudySession.matched_student_id == student_id,
            )
        )
        .order_by(StudySession.suggested_time)
    )
    return list(db.session.scalars(query))
