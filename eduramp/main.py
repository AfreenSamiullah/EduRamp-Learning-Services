"""
EduRamp Learning Services Pvt. Ltd.
Smart Learning Platform – Course & Student Management System
"""

import sys
from time import sleep
from auth import AuthManager, Role
from student_manager import StudentManager
from course_manager import CourseManager
from enrollment_manager import EnrollmentManager
from assessment_manager import AssessmentManager
from report_manager import ReportManager
from exceptions import (
    DuplicateStudentException, DuplicateCourseException, InvalidScoreException,
    EnrollmentException, CourseNotFoundException, StudentNotFoundException
)
from utils import print_header, print_menu, print_success, print_error, print_info, clear_screen


def admin_menu(student_mgr, course_mgr, enrollment_mgr, assessment_mgr, report_mgr, auth_mgr):
    while True:
        clear_screen()
        print_header("EduRamp LMS – Admin Panel")
        print_menu([
            ("1", "Add Student"),
            ("2", "Add Course"),
            ("3", "Enroll Student in Course"),
            ("4", "Assign Marks"),
            ("5", "View All Students"),
            ("6", "View All Courses"),
            ("7", "View Enrollments"),
            ("8", "View Reports"),
            ("9", "Search Student"),
            ("10", "Remove Student"),
            ("11", "Remove Course"),
            ("12", "Logout"),
        ])

        choice = input("\n  Enter your choice: ").strip()

        if choice == "1":
            add_student(student_mgr, auth_mgr)
        elif choice == "2":
            add_course(course_mgr)
        elif choice == "3":
            enroll_student(student_mgr, course_mgr, enrollment_mgr)
        elif choice == "4":
            assign_marks(student_mgr, course_mgr, enrollment_mgr, assessment_mgr)
        elif choice == "5":
            view_all_students(student_mgr)
        elif choice == "6":
            view_all_courses(course_mgr)
        elif choice == "7":
            view_enrollments(enrollment_mgr, student_mgr, course_mgr)
        elif choice == "8":
            view_reports(report_mgr, student_mgr, course_mgr, enrollment_mgr, assessment_mgr)
        elif choice == "9":
            search_student(student_mgr)
        elif choice == "10":
            remove_student(student_mgr, enrollment_mgr, assessment_mgr, auth_mgr)
        elif choice == "11":
            remove_course(course_mgr, enrollment_mgr, assessment_mgr)
        elif choice == "12":
            print_info("Logged out successfully.")
            break
        else:
            print_error("Invalid choice. Please try again.")
            input("\n  Press Enter to continue...")


def student_menu(student_mgr, course_mgr, enrollment_mgr, assessment_mgr, current_user):
    # Find student record by user_id (student_id)
    sid = current_user["user_id"]
    student = student_mgr.get_student_by_id(sid)

    if not student:
        print_error("Student record not found for this account.")
        input("\n  Press Enter to continue...")
        return

    while True:
        clear_screen()
        print_header(f"EduRamp LMS – Student Portal | {student['name']}")
        print_menu([
            ("1", "View My Profile"),
            ("2", "View Available Courses"),
            ("3", "View My Enrollments"),
            ("4", "View My Scores"),
            ("5", "Search Courses"),
            ("6", "Logout"),
        ])

        choice = input("\n  Enter your choice: ").strip()

        if choice == "1":
            view_student_profile(student)
        elif choice == "2":
            view_all_courses(course_mgr)
        elif choice == "3":
            view_my_enrollments(sid, enrollment_mgr, course_mgr)
        elif choice == "4":
            view_my_scores(sid, student, enrollment_mgr, course_mgr, assessment_mgr)
        elif choice == "5":
            search_course(course_mgr)
        elif choice == "6":
            print_info("Logged out successfully.")
            break
        else:
            print_error("Invalid choice.")
            input("\n  Press Enter to continue...")


# ─── Action Functions ────────────────────────────────────────────────────────

def add_student(student_mgr, auth_mgr):
    clear_screen()
    print_header("Add New Student")
    try:
        student_id = input("  Student ID    : ").strip()
        if not student_id:
            print_error("Student ID cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        name = input("  Full Name     : ").strip()
        if not name:
            print_error("Name cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        email = input("  Email Address : ").strip()
        if not email:
            print_error("Email cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        age_str = input("  Age           : ").strip()
        try:
            age = int(age_str)
            if age <= 0 or age > 120:
                print_error("Age must be between 1 and 120.")
                input("\n  Press Enter to continue...")
                return
        except ValueError:
            print_error("Age must be a valid integer.")
            input("\n  Press Enter to continue...")
            return
        try:
            student = student_mgr.add_student(student_id, name, email, age)
            # Also register the student in the authentication system
            auth_mgr.register_student(student_id, email)
            print_success(f"Student added! ID: {student['student_id']}")
            print_info(f"Default password: {student_id}{email.split('@')[0][:5]}")
        except DuplicateStudentException as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"An error occurred while adding student: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def add_course(course_mgr):
    clear_screen()
    print_header("Add New Course")
    try:
        course_id = input("  Course ID      : ").strip()
        if not course_id:
            print_error("Course ID cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        name = input("  Course Name    : ").strip()
        if not name:
            print_error("Course name cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        duration_str = input("  Duration(weeks): ").strip()
        try:
            duration = int(duration_str)
            if duration <= 0:
                print_error("Duration must be a positive integer.")
                input("\n  Press Enter to continue...")
                return
        except ValueError:
            print_error("Duration must be a valid integer.")
            input("\n  Press Enter to continue...")
            return
        instructor = input("  Instructor Name: ").strip()
        if not instructor:
            print_error("Instructor name cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        try:
            course = course_mgr.add_course(course_id, name, duration, instructor)
            print_success(f"Course added! ID: {course['course_id']}")
        except DuplicateCourseException as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"An error occurred while adding course: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def enroll_student(student_mgr, course_mgr, enrollment_mgr):
    clear_screen()
    print_header("Enroll Student in Course")
    try:
        sid = input("  Student ID: ").strip()
        if not sid:
            print_error("Student ID cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        cid = input("  Course ID : ").strip()
        if not cid:
            print_error("Course ID cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        try:
            enrollment_mgr.enroll(sid, cid, student_mgr, course_mgr)
            print_success(f"Student {sid} enrolled in course {cid} successfully.")
        except (EnrollmentException, StudentNotFoundException, CourseNotFoundException) as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"An error occurred during enrollment: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def assign_marks(student_mgr, course_mgr, enrollment_mgr, assessment_mgr):
    clear_screen()
    print_header("Assign Marks")
    try:
        sid = input("  Student ID: ").strip()
        if not sid:
            print_error("Student ID cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        cid = input("  Course ID : ").strip()
        if not cid:
            print_error("Course ID cannot be empty.")
            input("\n  Press Enter to continue...")
            return
        try:
            # Validate student and course exist
            if not student_mgr.get_student_by_id(sid):
                print_error(f"Student {sid} not found.")
                input("\n  Press Enter to continue...")
                return
            if not course_mgr.get_course_by_id(cid):
                print_error(f"Course {cid} not found.")
                input("\n  Press Enter to continue...")
                return
            if not enrollment_mgr.is_enrolled(sid, cid):
                print_error(f"Student {sid} is not enrolled in course {cid}.")
                input("\n  Press Enter to continue...")
                return
            marks_str = input("  Marks (0-100): ").strip()
            try:
                marks = float(marks_str)
            except ValueError:
                print_error("Marks must be a valid number.")
                input("\n  Press Enter to continue...")
                return
            assessment_mgr.assign_marks(sid, cid, marks)
            print_success(f"Marks {marks} assigned to student {sid} for course {cid}.")
        except (InvalidScoreException, EnrollmentException,
                StudentNotFoundException, CourseNotFoundException) as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"An error occurred while assigning marks: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def view_all_students(student_mgr):
    clear_screen()
    print_header("All Students")
    students = student_mgr.list_students()
    if not students:
        print_info("No students registered yet.")
    else:
        print(f"\n  {'ID':<12} {'Name':<22} {'Email':<30} {'Age'}")
        print("  " + "─" * 70)
        for s in students:
            print(f"  {s['student_id']:<12} {s['name']:<22} {s['email']:<30} {s['age']}")
    input("\n  Press Enter to continue...")


def view_all_courses(course_mgr):
    clear_screen()
    print_header("All Courses")
    courses = course_mgr.list_courses()
    if not courses:
        print_info("No courses available yet.")
    else:
        print(f"\n  {'ID':<12} {'Course Name':<28} {'Duration':<12} {'Instructor'}")
        print("  " + "─" * 70)
        for c in courses:
            print(f"  {c['course_id']:<12} {c['course_name']:<28} {str(c['duration_weeks'])+' wks':<12} {c['instructor']}")
    input("\n  Press Enter to continue...")


def view_enrollments(enrollment_mgr, student_mgr, course_mgr):
    clear_screen()
    print_header("Enrollment Records")
    enrollments = enrollment_mgr.list_enrollments()
    if not enrollments:
        print_info("No enrollments found.")
    else:
        print(f"\n  {'Student ID':<14} {'Student Name':<22} {'Course ID':<12} {'Course Name'}")
        print("  " + "─" * 72)
        for e in enrollments:
            s = student_mgr.get_student_by_id(e["student_id"])
            c = course_mgr.get_course_by_id(e["course_id"])
            sname = s["name"] if s else "Unknown"
            cname = c["course_name"] if c else "Unknown"
            print(f"  {e['student_id']:<14} {sname:<22} {e['course_id']:<12} {cname}")
    input("\n  Press Enter to continue...")


def view_reports(report_mgr, student_mgr, course_mgr, enrollment_mgr, assessment_mgr):
    clear_screen()
    print_header("Reports")
    try:
        print_menu([
            ("1", "Student-wise Performance Report"),
            ("2", "Course-wise Average Score Report"),
            ("3", "Back"),
        ])
        choice = input("\n  Enter choice: ").strip()
        try:
            if choice == "1":
                report_mgr.student_performance_report(student_mgr, course_mgr, enrollment_mgr, assessment_mgr)
            elif choice == "2":
                report_mgr.course_average_report(course_mgr, enrollment_mgr, assessment_mgr)
            elif choice != "3":
                print_error("Invalid choice.")
        except Exception as e:
            print_error(f"An error occurred while generating report: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    # choice 4 or else: just return


def search_student(student_mgr):
    clear_screen()
    print_header("Search Student")
    try:
        print("  1. Search by ID")
        print("  2. Search by Name (partial match)")
        mode = input("\n  Choose search mode: ").strip()
        if mode == "1":
            try:
                sid = input("  Enter Student ID: ").strip()
                if not sid:
                    print_error("Student ID cannot be empty.")
                else:
                    s = student_mgr.get_student_by_id(sid)
                    if s:
                        print_success("Student Found:")
                        print(f"\n  ID    : {s['student_id']}")
                        print(f"  Name  : {s['name']}")
                        print(f"  Email : {s['email']}")
                        print(f"  Age   : {s['age']}")
                    else:
                        print_error("No student found with that ID.")
            except Exception as e:
                print_error(f"An error occurred during search: {e}")
        elif mode == "2":
            try:
                keyword = input("  Enter name keyword: ").strip()
                if not keyword:
                    print_error("Search keyword cannot be empty.")
                else:
                    results = student_mgr.search_by_name(keyword)
                    if results:
                        print_success(f"Found {len(results)} result(s):")
                        print(f"\n  {'ID':<12} {'Name':<22} {'Email':<30} {'Age'}")
                        print("  " + "─" * 70)
                        for s in results:
                            print(f"  {s['student_id']:<12} {s['name']:<22} {s['email']:<30} {s['age']}")
                    else:
                        print_error("No students found matching that name.")
            except Exception as e:
                print_error(f"An error occurred during search: {e}")
        else:
            print_error("Invalid option.")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def search_course(course_mgr):
    clear_screen()
    print_header("Search Course")
    try:
        keyword = input("  Enter course name keyword: ").strip()
        if not keyword:
            print_error("Search keyword cannot be empty.")
        else:
            try:
                results = course_mgr.search_by_name(keyword)
                if results:
                    print(f"\n  {'ID':<12} {'Course Name':<28} {'Duration':<12} {'Instructor'}")
                    print("  " + "─" * 70)
                    for c in results:
                        print(f"  {c['course_id']:<12} {c['course_name']:<28} {str(c['duration_weeks'])+' wks':<12} {c['instructor']}")
                else:
                    print_error("No courses found.")
            except Exception as e:
                print_error(f"An error occurred during search: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def remove_student(student_mgr, enrollment_mgr, assessment_mgr, auth_mgr):
    clear_screen()
    print_header("Remove Student")
    try:
        sid = input("  Enter Student ID to remove: ").strip()
        if not sid:
            print_error("Student ID cannot be empty.")
        else:
            try:
                s = student_mgr.get_student_by_id(sid)
                if not s:
                    print_error("Student not found.")
                else:
                    confirm = input(f"  Remove student '{s['name']}'? (yes/no): ").strip().lower()
                    if confirm == "yes":
                        try:
                            student_mgr.remove_student(sid)
                            enrollment_mgr.remove_by_student(sid)
                            assessment_mgr.remove_by_student(sid)
                            auth_mgr.remove_user(sid)
                            print_success("Student removed.")
                        except Exception as e:
                            print_error(f"An error occurred while removing student: {e}")
                    else:
                        print_info("Cancelled.")
            except Exception as e:
                print_error(f"An error occurred: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def remove_course(course_mgr, enrollment_mgr, assessment_mgr):
    clear_screen()
    print_header("Remove Course")
    try:
        cid = input("  Enter Course ID to remove: ").strip()
        if not cid:
            print_error("Course ID cannot be empty.")
        else:
            try:
                c = course_mgr.get_course_by_id(cid)
                if not c:
                    print_error("Course not found.")
                else:
                    confirm = input(f"  Remove course '{c['course_name']}'? (yes/no): ").strip().lower()
                    if confirm == "yes":
                        try:
                            course_mgr.remove_course(cid)
                            enrollment_mgr.remove_by_course(cid)
                            assessment_mgr.remove_by_course(cid)
                            print_success("Course removed.")
                        except Exception as e:
                            print_error(f"An error occurred while removing course: {e}")
                    else:
                        print_info("Cancelled.")
            except Exception as e:
                print_error(f"An error occurred: {e}")
    except Exception as e:
        print_error(f"An unexpected error occurred: {e}")
    input("\n  Press Enter to continue...")


def view_student_profile(student):
    clear_screen()
    print_header("My Profile")
    print(f"\n  Student ID : {student['student_id']}")
    print(f"  Name       : {student['name']}")
    print(f"  Email      : {student['email']}")
    print(f"  Age        : {student['age']}")
    input("\n  Press Enter to continue...")


def view_my_enrollments(sid, enrollment_mgr, course_mgr):
    clear_screen()
    print_header("My Enrolled Courses")
    enrollments = [e for e in enrollment_mgr.list_enrollments() if e["student_id"] == sid]
    if not enrollments:
        print_info("You are not enrolled in any courses yet.")
    else:
        print(f"\n  {'Course ID':<12} {'Course Name':<28} {'Duration':<12} {'Instructor'}")
        print("  " + "─" * 70)
        for e in enrollments:
            c = course_mgr.get_course_by_id(e["course_id"])
            if c:
                print(f"  {c['course_id']:<12} {c['course_name']:<28} {str(c['duration_weeks'])+' wks':<12} {c['instructor']}")
    input("\n  Press Enter to continue...")


def view_my_scores(sid, student, enrollment_mgr, course_mgr, assessment_mgr):
    clear_screen()
    print_header("My Scores")
    enrollments = [e for e in enrollment_mgr.list_enrollments() if e["student_id"] == sid]
    if not enrollments:
        print_info("No enrollments found.")
    else:
        scores = assessment_mgr.get_scores_by_student(sid)
        total = 0
        count = 0
        print(f"\n  {'Course':<28} {'Marks':<10} {'Grade'}")
        print("  " + "─" * 50)
        for e in enrollments:
            c = course_mgr.get_course_by_id(e["course_id"])
            cname = c["course_name"] if c else e["course_id"]
            marks = scores.get(e["course_id"])
            if marks is not None:
                grade = assessment_mgr.get_grade(marks)
                print(f"  {cname:<28} {marks:<10.1f} {grade}")
                total += marks
                count += 1
            else:
                print(f"  {cname:<28} {'N/A':<10} -")
        if count > 0:
            print(f"\n  Average Score: {total/count:.2f}")
    input("\n  Press Enter to continue...")


# ─── Entry Point ─────────────────────────────────────────────────────────────

def main():
    # Initialise managers
    auth_mgr = AuthManager()
    student_mgr = StudentManager()
    course_mgr = CourseManager()
    enrollment_mgr = EnrollmentManager()
    assessment_mgr = AssessmentManager()
    report_mgr = ReportManager()

    clear_screen()
    print_header("Welcome to EduRamp Learning Services Pvt. Ltd.")
    print_info("Smart Learning Platform \n")
    sleep(3)  # Pause for 3 seconds before showing login menu

    while True:
        clear_screen()
        print_header("EduRamp LMS – Login")
        print("  1. Login as Admin")
        print("  2. Login as Student")
        print("  3. Exit")
        choice = input("\n  Enter choice: ").strip()

        if choice == "1":
            username = input("  Username: ").strip()
            password = input("  Password: ").strip()
            user = auth_mgr.login(username, password)
            if user and user["role"] == Role.ADMIN:
                print_success(f"Welcome, {username}!")
                input("  Press Enter to continue...")
                admin_menu(student_mgr, course_mgr, enrollment_mgr,
                           assessment_mgr, report_mgr, auth_mgr, user)
            else:
                print_error("Invalid credentials or not an admin account.")
                input("\n  Press Enter to continue...")

        elif choice == "2":
            username = input("  Student ID : ").strip()
            password = input("  Password   : ").strip()
            user = auth_mgr.login(username, password)
            if user and user["role"] == Role.STUDENT:
                # Get student name for personalized welcome message
                student = student_mgr.get_student_by_id(user["user_id"])
                student_name = student["name"] if student else username
                print_success(f"Welcome, {student_name}!")
                input("  Press Enter to continue...")
                student_menu(student_mgr, course_mgr, enrollment_mgr,
                             assessment_mgr, user)
            else:
                print_error("Invalid credentials or not a student account.")
                input("\n  Press Enter to continue...")

        elif choice == "3":
            clear_screen()
            print_info("Thank you for using EduRamp LMS. Goodbye!\n")
            sys.exit(0)
        else:
            print_error("Invalid choice.")
            input("\n  Press Enter to continue...")


if __name__ == "__main__":
    main()
