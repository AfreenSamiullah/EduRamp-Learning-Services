"""
Report Manager – generates various reports for the EduRamp LMS.
"""

from utils import print_header, print_info


class ReportManager:
    """Generates and displays analytical reports."""

    def student_performance_report(self, student_mgr, course_mgr, enrollment_mgr, assessment_mgr):
        """Print a full student-wise performance table."""
        from utils import clear_screen
        clear_screen()
        print_header("Student-wise Performance Report")

        students = student_mgr.list_students()
        if not students:
            print_info("No students registered.")
            input("\n  Press Enter to continue...")
            return

        for s in students:
            sid = s["student_id"]
            enrolled = enrollment_mgr.get_courses_for_student(sid)
            scores = assessment_mgr.get_scores_by_student(sid)
            avg = assessment_mgr.get_student_average(sid)

            print(f"\n  ── {s['name']} ({sid}) ─────────────────────────")
            if not enrolled:
                print("     No enrollments.")
                continue
            print(f"  {'Course':<28} {'Marks':<10} {'Grade'}")
            print("  " + "─" * 46)
            for cid in enrolled:
                c = course_mgr.get_course_by_id(cid)
                cname = c["course_name"] if c else cid
                marks = scores.get(cid)
                if marks is not None:
                    grade = assessment_mgr.get_grade(marks)
                    print(f"  {cname:<28} {marks:<10.1f} {grade}")
                else:
                    print(f"  {cname:<28} {'Pending':<10} -")
            if avg is not None:
                print(f"\n  Average: {avg:.2f}  |  Overall Grade: {assessment_mgr.get_grade(avg)}")

        input("\n  Press Enter to continue...")

    def course_average_report(self, course_mgr, enrollment_mgr, assessment_mgr):
        """Print course-wise average score."""
        from utils import clear_screen
        clear_screen()
        print_header("Course-wise Average Score Report")

        courses = course_mgr.list_courses()
        if not courses:
            print_info("No courses available.")
            input("\n  Press Enter to continue...")
            return

        print(f"\n  {'Course ID':<12} {'Course Name':<28} {'Enrolled':<10} {'Avg Score':<12}")
        print("  " + "─" * 62)

        for c in courses:
            cid = c["course_id"]
            enrolled_count = len(enrollment_mgr.get_students_for_course(cid))
            avg = assessment_mgr.get_course_average(cid)
            if avg is not None:
                grade = assessment_mgr.get_grade(avg)
                avg_display = f"{avg:.2f} ({grade})"
            else:
                avg_display = "No scores yet"
            print(f"  {cid:<12} {c['course_name']:<28} {enrolled_count:<10} {avg_display:<12}")

        input("\n  Press Enter to continue...")

