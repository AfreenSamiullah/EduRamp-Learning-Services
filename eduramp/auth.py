"""
Authentication Manager – simple role-based login system.
Supports Admin and Student roles.
"""

from enum import Enum
from file_storage import read_records, write_records

FILENAME = "users.txt"
FIELDS = ("user_id", "password", "role", "email")


def _generate_default_password(user_id: str, email: str) -> str:
    """Generate a default password: user_id + first 5 chars of email."""
    email_prefix = email.split("@")[0][:5] if "@" in email else email[:5]
    return user_id + email_prefix


class Role(str, Enum):
    ADMIN = "admin"
    STUDENT = "student"


class AuthManager:
    """
    Manages user authentication.
    Stores credentials in users.txt.
    Seeds default admin account on first run.
    """

    def __init__(self):
        self._users: dict[str, dict] = {}  # user_id → {user_id, password, role, email}
        self._load()
        self._seed_defaults()

    def _load(self) -> None:
        """Load users from file. Handle both old and new formats."""
        try:
            raw = read_records(FILENAME, FIELDS)
        except (FileNotFoundError, ValueError):
            # File doesn't exist or is malformed, start fresh
            self._users = {}
            return
        
        self._users = {}
        for d in raw:
            # Only load records that have the required user_id field
            if "user_id" in d and d.get("user_id"):
                self._users[d["user_id"]] = d

    def _save(self) -> None:
        records = list(self._users.values())
        write_records(FILENAME, records, FIELDS)

    def _seed_defaults(self) -> None:
        """Create a default admin account if none exists."""
        if "ADMIN" not in self._users:
            self.register("ADMIN", "adminadmin", Role.ADMIN, "admin@eduramp.com")

    def register(self, user_id: str, password: str, role: Role, email: str) -> dict:
        """Register a new user. Returns the user record."""
        user = {
            "user_id": user_id,
            "password": password,
            "role": role.value,
            "email": email,
        }
        self._users[user_id] = user
        self._save()
        return user

    def register_student(self, user_id: str, email: str) -> dict:
        """Register a student account. Password is auto-generated from ID and email."""
        password = _generate_default_password(user_id, email)
        return self.register(user_id, password, Role.STUDENT, email)

    def login(self, user_id: str, password: str) -> dict | None:
        """
        Attempt login. Returns the user dict on success, None on failure.
        """
        user = self._users.get(user_id)
        if not user:
            return None
        if user["password"] != password:
            return None
        return user

    def remove_user(self, user_id: str) -> bool:
        """Remove a user from the system. Returns True if removed, False if not found."""
        if user_id in self._users:
            del self._users[user_id]
            self._save()
            return True
        return False