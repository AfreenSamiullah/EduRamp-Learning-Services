"""
Enrollment Manager – handles student-course enrollment operations.
"""

from base_manager import BaseManager
from file_storage import read_records, write_records
from exceptions import (
    EnrollmentException, StudentNotFoundException, CourseNotFoundException
)

FILENAME = "enrollments.txt"
FIELDS = ("student_id", "course_id")


class Enrollment:
    """Represents a single enrollment record (student ↔ course)."""

    def __init__(self, student_id: str, course_id: str):
        self.student_id = student_id
        self.course_id = course_id

    def to_dict(self) -> dict:
        return {"student_id": self.student_id, "course_id": self.course_id}

    @classmethod
    def from_dict(cls, d: dict) -> "Enrollment":
        return cls(d["student_id"], d["course_id"])

    def key(self) -> tuple:
        return (self.student_id, self.course_id)

    def __repr__(self):
        return f"Enrollment({self.student_id} → {self.course_id})"


class EnrollmentManager(BaseManager):
    """
    Manages student-course enrollments.
    Uses a Set of tuples internally to enforce uniqueness efficiently.
    """

    def __init__(self):
        self._enrollments: list[Enrollment] = []
        self._key_set: set[tuple] = set()          # set of (student_id, course_id) tuples
        self.load()

    # ── BaseManager contract ──────────────────────────────────────────────

    def load(self) -> list:
        raw = read_records(FILENAME, FIELDS)
        self._enrollments = []
        self._key_set = set()
        for d in raw:
            try:
                e = Enrollment.from_dict(d)
                if e.key() not in self._key_set:
                    self._enrollments.append(e)
                    self._key_set.add(e.key())
            except KeyError:
                continue
        return [e.to_dict() for e in self._enrollments]

    def save(self) -> None:
        write_records(FILENAME, [e.to_dict() for e in self._enrollments], FIELDS)

    def list_all(self) -> list:
        return [e.to_dict() for e in self._enrollments]

    # ── Public API ────────────────────────────────────────────────────────

    def list_enrollments(self) -> list:
        return self.list_all()

    def enroll(self, student_id: str, course_id: str, student_mgr, course_mgr) -> dict:
        """
        Enroll a student in a course.
        Validates existence of both entities and checks for duplicates.
        """
        if not student_mgr.get_student_by_id(student_id):
            raise StudentNotFoundException(student_id)
        if not course_mgr.get_course_by_id(course_id):
            raise CourseNotFoundException(course_id)
        key = (student_id, course_id)
        if key in self._key_set:
            raise EnrollmentException(
                f"Student '{student_id}' is already enrolled in course '{course_id}'."
            )
        enrollment = Enrollment(student_id, course_id)
        self._enrollments.append(enrollment)
        self._key_set.add(key)
        self.save()
        return enrollment.to_dict()

    def is_enrolled(self, student_id: str, course_id: str) -> bool:
        return (student_id, course_id) in self._key_set

    def get_courses_for_student(self, student_id: str) -> list:
        """Return list of course_ids the student is enrolled in."""
        return [e.course_id for e in self._enrollments if e.student_id == student_id]

    def get_students_for_course(self, course_id: str) -> list:
        """Return list of student_ids enrolled in a course."""
        return [e.student_id for e in self._enrollments if e.course_id == course_id]

    def remove_by_student(self, student_id: str) -> None:
        """Remove all enrollments for a deleted student."""
        self._enrollments = [e for e in self._enrollments if e.student_id != student_id]
        self._key_set = {k for k in self._key_set if k[0] != student_id}
        self.save()

    def remove_by_course(self, course_id: str) -> None:
        """Remove all enrollments for a deleted course."""
        self._enrollments = [e for e in self._enrollments if e.course_id != course_id]
        self._key_set = {k for k in self._key_set if k[1] != course_id}
        self.save()
