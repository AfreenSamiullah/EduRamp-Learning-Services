"""
Assessment Manager – handles marks assignment and scoring logic.
"""

from base_manager import BaseManager
from file_storage import read_records, write_records
from exceptions import InvalidScoreException
from utils import validate_score

FILENAME = "scores.txt"
FIELDS = ("student_id", "course_id", "marks")

# Grade thresholds as a tuple of (min_score, grade_label) – immutable
GRADE_SCALE: tuple = (
    (90, "A+"),
    (80, "A"),
    (70, "B"),
    (60, "C"),
    (50, "D"),
    (0,  "F"),
)


class ScoreRecord:
    """Represents a student's score for a specific course."""

    def __init__(self, student_id: str, course_id: str, marks: float):
        self.student_id = student_id
        self.course_id = course_id
        self.marks = marks

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "course_id": self.course_id,
            "marks": str(self.marks),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "ScoreRecord":
        return cls(d["student_id"], d["course_id"], float(d["marks"]))

    def key(self) -> tuple:
        return (self.student_id, self.course_id)


class AssessmentManager(BaseManager):
    """
    Manages score records for student-course pairs.
    Inherits from BaseManager.
    """

    def __init__(self):
        self._scores: list[ScoreRecord] = []
        self._score_map: dict[tuple, ScoreRecord] = {}  # (sid, cid) → ScoreRecord
        self.load()

    # ── BaseManager contract ──────────────────────────────────────────────

    def load(self) -> list:
        raw = read_records(FILENAME, FIELDS)
        self._scores = []
        self._score_map = {}
        for d in raw:
            try:
                sr = ScoreRecord.from_dict(d)
                self._scores.append(sr)
                self._score_map[sr.key()] = sr
            except (KeyError, ValueError):
                continue
        return [sr.to_dict() for sr in self._scores]

    def save(self) -> None:
        write_records(FILENAME, [sr.to_dict() for sr in self._scores], FIELDS)

    def list_all(self) -> list:
        return [sr.to_dict() for sr in self._scores]

    # ── Public API ────────────────────────────────────────────────────────

    def assign_marks(self, student_id: str, course_id: str, marks: float) -> dict:
        """
        Assign or update marks for a student in a course.
        Raises InvalidScoreException if marks are out of range.
        """
        if not validate_score(marks):
            raise InvalidScoreException(marks)

        key = (student_id, course_id)
        if key in self._score_map:
            # Update existing record
            self._score_map[key].marks = marks
        else:
            sr = ScoreRecord(student_id, course_id, marks)
            self._scores.append(sr)
            self._score_map[key] = sr
        self.save()
        return self._score_map[key].to_dict()

    def get_scores_by_student(self, student_id: str) -> dict:
        """Return {course_id: marks} for a given student."""
        return {
            sr.course_id: sr.marks
            for sr in self._scores if sr.student_id == student_id
        }

    def get_scores_by_course(self, course_id: str) -> list:
        """Return list of marks for all students in a course."""
        return [sr.marks for sr in self._scores if sr.course_id == course_id]

    def get_course_average(self, course_id: str) -> float | None:
        marks = self.get_scores_by_course(course_id)
        if not marks:
            return None
        return sum(marks) / len(marks)

    def get_student_average(self, student_id: str) -> float | None:
        scores = self.get_scores_by_student(student_id)
        if not scores:
            return None
        values = list(scores.values())
        return sum(values) / len(values)

    def get_grade(self, marks: float) -> str:
        """Determine letter grade from the GRADE_SCALE tuple."""
        for threshold, grade in GRADE_SCALE:
            if marks >= threshold:
                return grade
        return "F"

    def remove_by_student(self, student_id: str) -> None:
        self._scores = [sr for sr in self._scores if sr.student_id != student_id]
        self._score_map = {k: v for k, v in self._score_map.items() if k[0] != student_id}
        self.save()

    def remove_by_course(self, course_id: str) -> None:
        self._scores = [sr for sr in self._scores if sr.course_id != course_id]
        self._score_map = {k: v for k, v in self._score_map.items() if k[1] != course_id}
        self.save()
