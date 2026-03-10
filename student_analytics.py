"""
Day-10 PM Assignment — student_analytics.py
Module: Student Performance Analytics
Author: Student
Date:   06/03/2026
Topics: def/return, *args/**kwargs, default params, type hints,
        Google-style docstrings, LEGB scope, lambda, closures
"""

from collections import defaultdict
from typing import Optional


# ─────────────────────────────────────────────
# FUNCTION 1 — create_student
# ─────────────────────────────────────────────

def create_student(name: str, roll: str, **marks: float) -> dict:
    """Create a student record dict with flexible subject marks.

    Args:
        name:    Student's full name. Must be non-empty.
        roll:    Unique roll number string (e.g. 'R001').
        **marks: Keyword arguments for subject marks
                 (e.g. math=85, python=92). Values must be 0–100.

    Returns:
        Dict with keys 'name', 'roll', 'marks' (nested dict),
        and 'attendance' defaulting to 100.0.

    Raises:
        ValueError: If name or roll is empty, or any mark is out of range.

    Example:
        >>> create_student('Amit', 'R001', math=85, python=92, ml=78)
        {'name': 'Amit', 'roll': 'R001', 'marks': {'math': 85, 'python': 92, 'ml': 78}, 'attendance': 100.0}
    """
    if not name.strip():
        raise ValueError("Student name cannot be empty.")
    if not roll.strip():
        raise ValueError("Roll number cannot be empty.")
    for subj, score in marks.items():
        if not (0 <= score <= 100):
            raise ValueError(f"Mark for '{subj}' must be 0–100, got {score}.")

    return {
        "name":       name.strip(),
        "roll":       roll.strip(),
        "marks":      dict(marks),
        "attendance": 100.0,
    }


# ─────────────────────────────────────────────
# FUNCTION 2 — calculate_gpa
# ─────────────────────────────────────────────

def calculate_gpa(*marks: float, scale: float = 10.0) -> float:
    """Calculate GPA from any number of subject marks.

    Args:
        *marks: Variable positional arguments — one float per subject.
                Each value must be in [0, 100].
        scale:  The GPA scale to map to. Defaults to 10.0.
                Common options: 10.0 (India), 4.0 (US).

    Returns:
        GPA rounded to 2 decimal places. Returns 0.0 for empty input.

    Raises:
        ValueError: If any mark is outside [0, 100] or scale <= 0.

    Example:
        >>> calculate_gpa(85, 92, 78)
        8.5
        >>> calculate_gpa(85, 92, 78, scale=4.0)
        3.4
    """
    if not marks:
        return 0.0
    if scale <= 0:
        raise ValueError(f"Scale must be positive, got {scale}.")
    for m in marks:
        if not (0 <= m <= 100):
            raise ValueError(f"Mark must be in [0, 100], got {m}.")

    average = sum(marks) / len(marks)
    return round(average / 100 * scale, 2)


# ─────────────────────────────────────────────
# FUNCTION 3 — get_top_performers
# ─────────────────────────────────────────────

def get_top_performers(
    students: list[dict],
    n: int = 5,
    subject: Optional[str] = None,
) -> list[dict]:
    """Return the top-n students sorted by overall average or a specific subject.

    Args:
        students: List of student dicts (created by create_student).
        n:        Number of top students to return. Defaults to 5.
                  Clamped to len(students) if larger.
        subject:  If given, rank by that subject's mark; otherwise by
                  the average across all subjects. Case-insensitive.

    Returns:
        List of up to n student dicts sorted by descending score.
        Returns empty list if students is empty or n < 1.

    Example:
        >>> get_top_performers(students, n=1, subject='python')
        [{'name': 'Amit', ...}]
    """
    if not students or n < 1:
        return []

    def _score(student: dict) -> float:
        marks: dict = student.get("marks", {})
        if subject:
            # Case-insensitive subject lookup
            lower_marks = {k.lower(): v for k, v in marks.items()}
            return lower_marks.get(subject.lower(), 0.0)
        return sum(marks.values()) / len(marks) if marks else 0.0

    sorted_students = sorted(students, key=_score, reverse=True)
    return sorted_students[:min(n, len(sorted_students))]


# ─────────────────────────────────────────────
# FUNCTION 4 — generate_report
# ─────────────────────────────────────────────

def generate_report(student: dict, **options) -> str:
    """Generate a formatted text report for a student.

    Args:
        student:        Student dict produced by create_student.
        **options:      Display options (all default to False/True):
            include_rank  (bool, default False):  Show class rank if provided.
            include_grade (bool, default True):   Show letter grade.
            verbose       (bool, default False):  Show per-subject marks.
            rank          (int,  default None):   Rank value for include_rank.

    Returns:
        Multi-line string report. Returns 'No data.' for empty/invalid input.

    Example:
        >>> print(generate_report(student, include_grade=True, verbose=True))
    """
    if not student:
        return "No data."

    include_grade  = options.get("include_grade",  True)
    include_rank   = options.get("include_rank",   False)
    verbose        = options.get("verbose",        False)
    rank           = options.get("rank",           None)

    marks: dict    = student.get("marks", {})
    avg            = sum(marks.values()) / len(marks) if marks else 0.0
    gpa            = calculate_gpa(*marks.values()) if marks else 0.0

    # Letter grade
    grade = (
        "A" if avg >= 80 else
        "B" if avg >= 70 else
        "C" if avg >= 60 else
        "D"
    )

    lines = [
        f"{'─' * 40}",
        f"  Student Report: {student.get('name', 'N/A')}",
        f"  Roll No. : {student.get('roll', 'N/A')}",
        f"  Average  : {avg:.2f} / 100",
        f"  GPA      : {gpa} / 10.0",
        f"  Attend.  : {student.get('attendance', 'N/A')}%",
    ]
    if include_rank and rank is not None:
        lines.append(f"  Rank     : #{rank}")
    if include_grade:
        lines.append(f"  Grade    : {grade}")
    if verbose and marks:
        lines.append("  Subjects :")
        for subj, score in marks.items():
            lines.append(f"    {subj.title():12s}: {score}")
    lines.append("─" * 40)
    return "\n".join(lines)


# ─────────────────────────────────────────────
# FUNCTION 5 — classify_students
# ─────────────────────────────────────────────

def classify_students(students: list[dict]) -> dict[str, list[dict]]:
    """Classify students into grade bands A/B/C/D by overall average.

        A: avg >= 80
        B: 70 <= avg < 80
        C: 60 <= avg < 70
        D: avg < 60

    Args:
        students: List of student dicts.

    Returns:
        defaultdict(list) with keys 'A', 'B', 'C', 'D'.
        All four keys are always present.

    Example:
        >>> classified = classify_students(students)
        >>> print([s['name'] for s in classified['A']])
    """
    result: defaultdict[str, list] = defaultdict(list)
    # Ensure all bands exist even when empty
    for band in ("A", "B", "C", "D"):
        _ = result[band]

    for student in students:
        marks = student.get("marks", {})
        avg = sum(marks.values()) / len(marks) if marks else 0.0
        if avg >= 80:
            result["A"].append(student)
        elif avg >= 70:
            result["B"].append(student)
        elif avg >= 60:
            result["C"].append(student)
        else:
            result["D"].append(student)

    return dict(result)


# ─────────────────────────────────────────────
# SAMPLE DATA  (used by demo & tests)
# ─────────────────────────────────────────────

SAMPLE_STUDENTS = [
    create_student("Amit",    "R001", math=85, python=92, ml=78),
    create_student("Priya",   "R002", math=95, python=88, ml=91),
    create_student("Ravi",    "R003", math=60, python=55, ml=62),
    create_student("Sneha",   "R004", math=72, python=76, ml=70),
    create_student("Karan",   "R005", math=45, python=50, ml=48),
    create_student("Meera",   "R006", math=88, python=94, ml=85),
    create_student("Dev",     "R007", math=65, python=70, ml=68),
]


# ─────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  STUDENT ANALYTICS — DEMO")
    print("=" * 50)

    # GPA
    print(f"\ncalculate_gpa(85, 92, 78)          = {calculate_gpa(85, 92, 78)}")
    print(f"calculate_gpa(85, 92, 78, scale=4) = {calculate_gpa(85, 92, 78, scale=4.0)}")
    print(f"calculate_gpa()                    = {calculate_gpa()}")

    # Top performers
    top = get_top_performers(SAMPLE_STUDENTS, n=3)
    print(f"\nTop 3 overall: {[s['name'] for s in top]}")
    top_py = get_top_performers(SAMPLE_STUDENTS, n=2, subject="python")
    print(f"Top 2 in Python: {[s['name'] for s in top_py]}")

    # Report
    print("\n" + generate_report(SAMPLE_STUDENTS[0], verbose=True, include_rank=True, rank=3))

    # Classify
    classified = classify_students(SAMPLE_STUDENTS)
    print("Classification:")
    for band, group in classified.items():
        print(f"  Grade {band}: {[s['name'] for s in group]}")
