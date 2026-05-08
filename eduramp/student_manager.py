"""
Student Manager – handles all student CRUD operations.
"""

from base_manager import BaseManager
from file_storage import read_records, write_records
from exceptions import DuplicateStudentException, InvalidEmailException
from utils import validate_email

FILENAME = "students.txt"
FIELDS = ("student_id", "name", "email", "age")


class Student:
    """Represents a single student entity."""

    def __init__(self, student_id: str, name: str, email: str, age: int):
        self.student_id: str = student_id
        self.name: str = name
        self.email: str = email
        self.age: int = age

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "email": self.email,
            "age": self.age,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Student":
        return cls(
            student_id=d["student_id"],
            name=d["name"],
            email=d["email"],
            age=int(d["age"]),
        )

    def __repr__(self):
        return f"Student({self.student_id}, {self.name}, {self.email})"


class StudentManager(BaseManager):
    """
    Manages the full lifecycle of Student records.
    Inherits from BaseManager (abstract class).
    """

    def __init__(self):
        self._students: list[Student] = []   # list of Student objects
        self._email_index: dict[str, Student] = {}   # email → Student
        self._id_index: dict[str, Student] = {}      # id → Student
        self.load()

    # ── BaseManager contract ──────────────────────────────────────────────

    def load(self) -> list:
        raw = read_records(FILENAME, FIELDS)
        self._students = []
        self._email_index = {}
        self._id_index = {}
        for d in raw:
            try:
                s = Student.from_dict(d)
                self._students.append(s)
                self._email_index[s.email.lower()] = s
                self._id_index[s.student_id] = s
            except (KeyError, ValueError):
                continue  # skip corrupted records
        return [s.to_dict() for s in self._students]

    def save(self) -> None:
        write_records(FILENAME, [s.to_dict() for s in self._students], FIELDS)

    def list_all(self) -> list:
        return [s.to_dict() for s in self._students]

    # ── Public API ────────────────────────────────────────────────────────

    def list_students(self) -> list:
        return self.list_all()

    def add_student(self, student_id: str, name: str, email: str, age: int) -> dict:
        email = email.strip()
        if not validate_email(email):
            raise InvalidEmailException(email)
        if email.lower() in self._email_index:
            raise DuplicateStudentException(email=email)
        if student_id in self._id_index:
            raise DuplicateStudentException(student_id=student_id)

        student = Student(student_id, name.strip(), email, age)
        self._students.append(student)
        self._email_index[email.lower()] = student
        self._id_index[student_id] = student
        self.save()
        return student.to_dict()

    def get_student_by_id(self, sid: str) -> dict | None:
        s = self._id_index.get(sid)
        return s.to_dict() if s else None

    def search_by_name(self, keyword: str) -> list:
        """Case-insensitive partial match on name."""
        kw = keyword.lower()
        return [s.to_dict() for s in self._students if kw in s.name.lower()]

    def remove_student(self, sid: str) -> bool:
        s = self._id_index.get(sid)
        if not s:
            return False
        self._students.remove(s)
        del self._id_index[sid]
        del self._email_index[s.email.lower()]
        self.save()
        return True