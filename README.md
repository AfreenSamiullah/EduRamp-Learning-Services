# 🎓 EduRamp Learning Services Pvt. Ltd.
### Smart Learning Platform — Console-based Mini LMS

A fully functional **Learning Management System (LMS)** built in pure Python — no frameworks, no external libraries, no database. Manages students, courses, enrollments, and assessments through a clean command-line interface, with all data persisted to plain text files.

Built as a Python case study demonstrating **OOP, file handling, exception handling, data structures, and input validation** in a real-world application.

---

## 📋 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [Python Concepts Demonstrated](#-python-concepts-demonstrated)
- [Getting Started](#-getting-started)
- [Usage](#-usage)
- [Default Credentials](#-default-credentials)
- [Data Storage](#-data-storage)
- [Custom Exceptions](#-custom-exceptions)

---

## ✨ Features

| Module | What it does |
|---|---|
| **Student Management** | Add, view, search (by ID or partial name), and remove students |
| **Course Management** | Add, list, search, and remove courses with manual ID entry |
| **Enrollment System** | Enroll students in courses — duplicate and invalid ID prevention built in |
| **Assessment & Scoring** | Assign marks (0–100), auto-calculate letter grades (A+ to F) |
| **Reports** | Student-wise performance report, course-wise average score report |
| **Authentication** | Role-based login — Admin (full access) and Student (personal data only) |
| **File Persistence** | All data survives program restarts via pipe-delimited `.txt` files |
| **Input Validation** | Email regex, numeric type checks, range validation, duplicate prevention |

---

## 📁 Project Structure

```
eduramp/
│
├── main.py                 # Entry point — menu-driven UI, wires all managers
├── base_manager.py         # Abstract base class (interface) for all managers
├── student_manager.py      # Student CRUD — list, dict indexes for O(1) lookup
├── course_manager.py       # Course CRUD — name and ID duplicate prevention
├── enrollment_manager.py   # Enrollment logic — Set-based duplicate check
├── assessment_manager.py   # Marks, grading, averages
├── report_manager.py       # Student performance + course average reports
├── auth.py                 # Role-based auth (Admin / Student) using Enum
├── file_storage.py         # Centralised pipe-delimited file read/write
├── exceptions.py           # 7 custom exceptions inheriting base exception
├── utils.py                # Email regex, score validation, UI helpers
│
└── data/                   # Auto-created on first run
    ├── students.txt
    ├── courses.txt
    ├── enrollments.txt
    ├── scores.txt
    └── users.txt
```

---

## 🐍 Python Concepts Demonstrated

### Collections — All four types, each chosen for a reason

```python
# list — ordered, iterable collection of objects
self._students: list[Student] = []

# dict — O(1) lookup by key (email → Student, id → Student)
self._email_index: dict[str, Student] = {}
self._id_index: dict[str, Student] = {}

# set — O(1) duplicate prevention for enrollment pairs
self._key_set: set[tuple] = set()   # {("STU001", "CRS001"), ...}

# tuple — immutable constant (grade scale, field definitions)
GRADE_SCALE: tuple = (
    (90, "A+"), (80, "A"), (70, "B"),
    (60, "C"), (50, "D"), (0,  "F"),
)
```

### OOP — Abstract base class + two-tier class design

```python
# Abstract base class acts as a contract / interface
class BaseManager(ABC):
    @abstractmethod
    def load(self) -> list: pass   # must implement — or Python raises TypeError

    @abstractmethod
    def save(self) -> None: pass

    @abstractmethod
    def list_all(self) -> list: pass

# Entity class — represents data
class Student:
    def __init__(self, student_id, name, email, age): ...
    def to_dict(self) -> dict: ...
    def from_dict(cls, d) -> "Student": ...

# Manager class — inherits BaseManager, implements behaviour
class StudentManager(BaseManager):
    def load(self): ...   # ✔ implemented
    def save(self): ...   # ✔ implemented
    def list_all(self): ...  # ✔ implemented
```

### Custom Exception Hierarchy

```python
EduRampBaseException          ← root
├── DuplicateStudentException
├── DuplicateCourseException
├── InvalidScoreException
├── EnrollmentException
├── StudentNotFoundException
├── CourseNotFoundException
└── InvalidEmailException
```

### File Handling

```python
# Pipe-delimited format — avoids comma conflicts in names/emails
# students.txt → STU001|Alice Johnson|alice@example.com|22

with open(path, "r", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split("|")
        record = dict(zip(fields, parts))
```

### Input Validation

```python
EMAIL_REGEX = re.compile(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$")

def validate_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email.strip()))

def validate_score(score: float) -> bool:
    return 0.0 <= score <= 100.0
```

---

## 🚀 Getting Started

**Requirements:** Python 3.10 or higher. No external packages needed.

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/eduramp-lms.git
cd eduramp-lms/eduramp

# 2. Run the application
python main.py
```

The `data/` folder and all `.txt` files are created automatically on first run.

---

## 💻 Usage

### Admin Menu

```
[1]  Add Student
[2]  Add Course
[3]  Enroll Student in Course
[4]  Assign Marks
[5]  View All Students
[6]  View All Courses
[7]  View Enrollments
[8]  View Reports
[9]  Search Student
[10] Remove Student
[11] Remove Course
[12] Logout
```

### Student Menu

```
[1]  View My Profile
[2]  View Available Courses
[3]  View My Enrollments
[4]  View My Scores
[5]  Search Courses
[6]  Logout
```

---

## 🔑 Default Credentials

| Role | Username | Password |
|---|---|---|
| Admin | `ADMIN` | `adminadmin` |
| Student | `<Student ID>` | `<Student ID>` + first 5 chars of email |

**Example:** Student ID = `STU001`, Email = `alice@example.com`
→ Password = `STU001alice`

The default password is displayed to the Admin when a student is created so it can be shared with the student.

---

## 💾 Data Storage

All data is stored in the `data/` directory as pipe-delimited plain text files:

```
students.txt    →  STU001|Alice Johnson|alice@example.com|22
courses.txt     →  CRS001|Python Basics|8|Dr. Gupta
enrollments.txt →  STU001|CRS001
scores.txt      →  STU001|CRS001|87.5
users.txt       →  STU001|STU001alice|student|alice@example.com
```

Pipes (`|`) are used instead of commas because names and email addresses can contain commas, which would break CSV parsing.

---

## ⚠️ Custom Exceptions

| Exception | When it's raised |
|---|---|
| `DuplicateStudentException` | Email or Student ID already exists |
| `DuplicateCourseException` | Course name or Course ID already exists |
| `InvalidScoreException` | Marks outside the 0–100 range |
| `EnrollmentException` | Duplicate enrollment attempt |
| `StudentNotFoundException` | Student ID not found |
| `CourseNotFoundException` | Course ID not found |
| `InvalidEmailException` | Email fails regex format validation |

---

## 🏗️ Architecture

```
┌─────────────────────────────────┐
│           main.py               │  ← UI layer (menus, input, display)
└────────────────┬────────────────┘
                 │ uses
┌────────────────▼────────────────┐
│         Manager Layer           │  ← Business logic
│  StudentManager  CourseManager  │
│  EnrollmentManager              │  All inherit BaseManager (ABC)
│  AssessmentManager ReportMgr    │
└────────────────┬────────────────┘
                 │ uses
┌────────────────▼────────────────┐
│   auth.py  exceptions.py        │  ← Support layer
│   utils.py  file_storage.py     │
└────────────────┬────────────────┘
                 │ reads/writes
┌────────────────▼────────────────┐
│         data/*.txt files        │  ← Persistence layer
└─────────────────────────────────┘
```

---
