"""
Course Manager – handles all course CRUD operations.
"""

from base_manager import BaseManager
from file_storage import read_records, write_records
from exceptions import DuplicateCourseException

FILENAME = "courses.txt"
FIELDS = ("course_id", "course_name", "duration_weeks", "instructor")


class Course:
    """Represents a single course entity."""

    def __init__(self, course_id: str, course_name: str, duration_weeks: int, instructor: str):
        self.course_id: str = course_id
        self.course_name: str = course_name
        self.duration_weeks: int = duration_weeks
        self.instructor: str = instructor

    def to_dict(self) -> dict:
        return {
            "course_id": self.course_id,
            "course_name": self.course_name,
            "duration_weeks": self.duration_weeks,
            "instructor": self.instructor,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Course":
        return cls(
            course_id=d["course_id"],
            course_name=d["course_name"],
            duration_weeks=int(d["duration_weeks"]),
            instructor=d["instructor"],
        )

    def __repr__(self):
        return f"Course({self.course_id}, {self.course_name})"


class CourseManager(BaseManager):
    """
    Manages the full lifecycle of Course records.
    Inherits from BaseManager (abstract class).
    """

    def __init__(self):
        self._courses: list[Course] = []
        self._id_index: dict[str, Course] = {}
        self._name_index: dict[str, Course] = {}  
        self.load()

    # ── BaseManager contract ──────────────────────────────────────────────

    def load(self) -> list:
        raw = read_records(FILENAME, FIELDS)
        self._courses = []
        self._id_index = {}
        self._name_index = {}
        for d in raw:
            try:
                c = Course.from_dict(d)
                self._courses.append(c)
                self._id_index[c.course_id] = c
                self._name_index[c.course_name.lower()] = c
            except (KeyError, ValueError):
                continue
        return [c.to_dict() for c in self._courses]

    def save(self) -> None:
        write_records(FILENAME, [c.to_dict() for c in self._courses], FIELDS)

    def list_all(self) -> list:
        return [c.to_dict() for c in self._courses]

    # ── Public API ────────────────────────────────────────────────────────

    def list_courses(self) -> list:
        return self.list_all()

    def add_course(self, course_id: str, course_name: str, duration_weeks: int, instructor: str) -> dict:
        """Add a new course with manual course_id. Raises DuplicateCourseException if name or ID already exists."""
        name_key = course_name.strip().lower()
        if name_key in self._name_index:
            raise DuplicateCourseException(name=course_name)
        if course_id in self._id_index:
            raise DuplicateCourseException(course_id=course_id)

        course = Course(course_id, course_name.strip(), duration_weeks, instructor.strip())
        self._courses.append(course)
        self._id_index[course_id] = course
        self._name_index[name_key] = course
        self.save()
        return course.to_dict()

    def get_course_by_id(self, cid: str) -> dict | None:
        c = self._id_index.get(cid)
        return c.to_dict() if c else None

    def search_by_name(self, keyword: str) -> list:
        """Case-insensitive partial match on course name."""
        kw = keyword.lower()
        return [c.to_dict() for c in self._courses if kw in c.course_name.lower()]

    def remove_course(self, cid: str) -> bool:
        c = self._id_index.get(cid)
        if not c:
            return False
        self._courses.remove(c)
        del self._id_index[cid]
        key = c.course_name.lower()
        if key in self._name_index:
            del self._name_index[key]
        self.save()
        return True