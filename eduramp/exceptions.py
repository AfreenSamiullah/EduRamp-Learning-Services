"""
Custom Exception Classes for EduRamp LMS
"""


class EduRampBaseException(Exception):
    """Base exception for all EduRamp custom exceptions."""
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

    def __str__(self):
        return f"[EduRamp Error] {self.message}"


class DuplicateStudentException(EduRampBaseException):
    """Raised when trying to add a student with an email or student ID that already exists."""
    def __init__(self, email: str = None, student_id: str = None):
        if email:
            super().__init__(f"A student with email '{email}' already exists.")
        elif student_id:
            super().__init__(f"A student with ID '{student_id}' already exists.")
        else:
            super().__init__("This student already exists.")


class InvalidScoreException(EduRampBaseException):
    """Raised when a score value is outside the allowed range (0–100)."""
    def __init__(self, score):
        super().__init__(f"Score '{score}' is invalid. Marks must be between 0 and 100.")


class EnrollmentException(EduRampBaseException):
    """Raised for enrollment-related errors (duplicates, invalid state)."""
    def __init__(self, message: str):
        super().__init__(message)


class StudentNotFoundException(EduRampBaseException):
    """Raised when a student ID or email lookup fails."""
    def __init__(self, identifier: str):
        super().__init__(f"Student '{identifier}' not found.")


class CourseNotFoundException(EduRampBaseException):
    """Raised when a course ID lookup fails."""
    def __init__(self, identifier: str):
        super().__init__(f"Course '{identifier}' not found.")


class InvalidEmailException(EduRampBaseException):
    """Raised when an email address fails format validation."""
    def __init__(self, email: str):
        super().__init__(f"'{email}' is not a valid email address.")
        

class DuplicateCourseException(EduRampBaseException):
    """Raised when trying to add a course with a name or ID that already exists."""
    def __init__(self, name: str = None, course_id: str = None):
        if name:
            super().__init__(f"A course named '{name}' already exists.")
        elif course_id:
            super().__init__(f"A course with ID '{course_id}' already exists.")
        else:
            super().__init__("This course already exists.")
