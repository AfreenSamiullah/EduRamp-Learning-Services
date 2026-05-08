"""
Utility helpers for EduRamp LMS
"""

import os
import re


# ─── Terminal UI Helpers ──────────────────────────────────────────────────────

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title: str):
    width = 66
    print("\n  " + "═" * width)
    print(f"  ║{'  ' + title:^{width - 2}}║")
    print("  " + "═" * width + "\n")


def print_menu(options: list):
    """options: list of (key, label) tuples"""
    for key, label in options:
        print(f"    [{key}]  {label}")


def print_success(msg: str):
    print(f"\n  ✔  {msg}")


def print_error(msg: str):
    print(f"\n  ✘  {msg}")


def print_info(msg: str):
    print(f"\n  ℹ  {msg}")


# ─── Validation Helpers ───────────────────────────────────────────────────────

EMAIL_REGEX = re.compile(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$")


def validate_email(email: str) -> bool:
    """Return True if email matches a basic valid format."""
    return bool(EMAIL_REGEX.match(email.strip()))


def validate_score(score: float) -> bool:
    """Return True if score is within 0–100."""
    return 0.0 <= score <= 100.0