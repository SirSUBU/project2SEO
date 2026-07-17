import sqlalchemy as sa

from app import db
from app.database import add_match
from app.models import User #since some functions compare table values (and scan)


COURSE_ALIASES = {
    # Introductory CS & Programming 
    "intro to cs": "intro to computer science",
    "intro computer science": "intro to computer science",
    "cs intro": "intro to computer science",
    "cs 1": "intro to computer science",
    "cs 101": "intro to computer science",
    "intro to programming": "intro to computer science",
    "object oriented programming": "object-oriented programming",
    "oop": "object-oriented programming",

    # Core CS Sequence 
    "ds": "data structures",
    "data structures": "data structures",
    "dsa": "data structures and algorithms",
    "algo": "algorithms",
    "algos": "algorithms",
    "design and analysis of algorithms": "algorithms",
    
    # Systems & Architecture 
    "comp arch": "computer architecture",
    "computer arch": "computer architecture",
    "systems": "computer systems",
    "os": "operating systems",
    "operating systems": "operating systems",
    
    # Applied CS 
    "swe": "software engineering",
    "soft eng": "software engineering",
    "db": "database systems",
    "databases": "database systems",
    "intro to databases": "database systems",
    "dbms": "database systems",
    
    # Core Mathematics
    "calc 1": "calculus i",
    "calculus 1": "calculus i",
    "calc i": "calculus i",
    
    "calc 2": "calculus ii",
    "calculus 2": "calculus ii",
    "calc ii": "calculus ii",
    
    "calc 3": "calculus iii",
    "calculus 3": "calculus iii",
    "multivariable calc": "calculus iii",
    "multi": "calculus iii",
    "multivar": "calculus iii",
    
    "lin alg": "linear algebra",
    "linear": "linear algebra",
    
    "discrete": "discrete mathematics",
    "discrete math": "discrete mathematics",
    "discrete structures": "discrete mathematics",
    
    "diff eq": "differential equations",
    "diffeq": "differential equations",
    "ode": "differential equations",
    
    "stats": "statistics",
    "prob stat": "probability and statistics",
    "probability": "probability and statistics",
    
    # Other Common Gen-Eds
    "english comp": "english composition",
}

def clean_text(value):
    """Make user text easier to compare."""
    if value is None:
        return ""
    return value.strip().lower()


def normalize_course_name(course_name):
    """Treat common course names as the same topic."""
    course_name = clean_text(course_name).replace("&", "and")
    return COURSE_ALIASES.get(course_name, course_name)

def get_course_names(student):
    """Return normalized course names for one student."""
    return {
        normalize_course_name(course.course_name)
        for course in student.courses
    }

def get_shared_courses(student, other_student):
    """Return courses both students have in common."""
    return get_course_names(student) & get_course_names(other_student)

def score_students(student, other_student):
    """Score how well two student profiles match."""
    score = 0
    #old logic taken from yasin (project 1)
    if clean_text(student.school) == clean_text(other_student.school):
        score += 25
    if clean_text(student.major) == clean_text(other_student.major):
        score += 25
    if clean_text(student.study_style) == clean_text(other_student.study_style):
        score += 10

    shared_courses = get_shared_courses(student, other_student)
    score += min(len(shared_courses) * 20, 40)

    return min(score, 100)

def explain_score(student, other_student):
    """Return short reasons why two students matched. More for debugging???"""
    reasons = []

    if clean_text(student.school) == clean_text(other_student.school):
        reasons.append("same school")
    if clean_text(student.major) == clean_text(other_student.major):
        reasons.append("same major")
    if clean_text(student.study_style) == clean_text(other_student.study_style):
        reasons.append("same study style")

    shared_courses = sorted(get_shared_courses(student, other_student))
    if shared_courses:
        reasons.append("shared courses: {}".format(", ".join(shared_courses)))

    return reasons

def find_match_candidates(student_id, limit=5, minimum_score=1):
    """Rank possible matches for one student."""
    student = db.session.get(User, student_id) #built in sql alch db lookup (more below)
    if student is None:
        raise ValueError("Student ID {} does not exist.".format(student_id))

    query = sa.select(User).where(User.id != student_id)
    other_students = list(db.session.scalars(query))
    results = []

    for other_student in other_students:
        score = score_students(student, other_student)

        if score < minimum_score:
            continue

        results.append({
            "student": other_student,
            "score": score,
            "reasons": explain_score(student, other_student),
        })

    results.sort(
        key=lambda result: (
            -result["score"],
            result["student"].username.lower(),
        ),
    )
    return results[:limit]

def save_match_candidate(student_id, matched_student_id):
    """Score and save one match."""
    student = db.session.get(User, student_id)
    other_student = db.session.get(User, matched_student_id)

    if student is None:
        raise ValueError("Student ID {} does not exist.".format(student_id))
    if other_student is None:
        raise ValueError(
            "Student ID {} does not exist.".format(matched_student_id)
        )

    score = score_students(student, other_student)
    return add_match(student_id, matched_student_id, score, saved=True)

def save_top_matches(student_id, limit=3):
    """Save the best matches for one student. Logic imported from yasin (project 1)"""
    candidates = find_match_candidates(student_id, limit=limit)
    saved_matches = []

    for candidate in candidates:
        match = add_match(
            student_id,
            candidate["student"].id,
            candidate["score"],
            saved=True,
        )
        saved_matches.append(match)

    return saved_matches
