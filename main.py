"""
main.py - Entry point for the Student Attendance Management System
Menu-driven console application
"""

import os
import sys
from database import initialize_database
from students  import (register_student, view_all_students, search_student,
                       update_student, delete_student)
from courses   import (create_course, view_all_courses, update_course,
                       delete_course, enroll_student, view_enrollments)
from attendance import mark_attendance, view_attendance_history
from reports   import (attendance_percentage, below_threshold_report,
                       course_wise_report, daily_summary,
                       absent_students_report, monthly_summary)


# -- Styling helpers -----------------------------------------------------------

BANNER = r"""
+==================================================================+
|        STUDENT ATTENDANCE MANAGEMENT SYSTEM                      |
|        Powered by Python + SQLite                                |
+==================================================================+
"""

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\n  Press ENTER to continue...")

def print_menu(title: str, options: list[tuple[str, str]]):
    print(f"\n  +-- {title} {'-' * max(0, 55 - len(title))}+")
    for key, label in options:
        print(f"  |  {key:<4} {label:<52}|")
    print(f"  +{'-' * 60}+")
    return input("  ->  Your choice: ").strip()


# -- Sub-menus -----------------------------------------------------------------

def students_menu():
    while True:
        clear()
        print(BANNER)
        choice = print_menu("👤  Student Management", [
            ("1", "Register new student"),
            ("2", "View all students"),
            ("3", "Search student"),
            ("4", "Update student info"),
            ("5", "Delete student"),
            ("0", "<- Back to Main Menu"),
        ])
        if   choice == "1": register_student()
        elif choice == "2": view_all_students()
        elif choice == "3": search_student()
        elif choice == "4": update_student()
        elif choice == "5": delete_student()
        elif choice == "0": break
        else: print("  [!]  Invalid option.")
        pause()


def courses_menu():
    while True:
        clear()
        print(BANNER)
        choice = print_menu("📚  Course & Enrollment Management", [
            ("1", "Create new course"),
            ("2", "View all courses"),
            ("3", "Update course"),
            ("4", "Delete course"),
            ("5", "Enroll student in course"),
            ("6", "View all enrollments"),
            ("0", "<- Back to Main Menu"),
        ])
        if   choice == "1": create_course()
        elif choice == "2": view_all_courses()
        elif choice == "3": update_course()
        elif choice == "4": delete_course()
        elif choice == "5": enroll_student()
        elif choice == "6": view_enrollments()
        elif choice == "0": break
        else: print("  [!]  Invalid option.")
        pause()


def attendance_menu():
    while True:
        clear()
        print(BANNER)
        choice = print_menu("📋  Attendance Management", [
            ("1", "Mark daily attendance"),
            ("2", "View attendance history"),
            ("0", "<- Back to Main Menu"),
        ])
        if   choice == "1": mark_attendance()
        elif choice == "2": view_attendance_history()
        elif choice == "0": break
        else: print("  [!]  Invalid option.")
        pause()


def reports_menu():
    while True:
        clear()
        print(BANNER)
        choice = print_menu("📊  Reports & Analytics", [
            ("1", "Attendance % (student + course)"),
            ("2", "Students below 75% attendance  [!]"),
            ("3", "Course-wise attendance report"),
            ("4", "Daily attendance summary"),
            ("5", "Absent students report"),
            ("6", "Monthly attendance summary"),
            ("7", "Custom threshold report"),
            ("0", "<- Back to Main Menu"),
        ])
        if   choice == "1": attendance_percentage()
        elif choice == "2": below_threshold_report(75.0)
        elif choice == "3": course_wise_report()
        elif choice == "4": daily_summary()
        elif choice == "5": absent_students_report()
        elif choice == "6": monthly_summary()
        elif choice == "7":
            try:
                t = float(input("  Enter threshold % (e.g. 60): "))
                below_threshold_report(t)
            except ValueError:
                print("  [ERR]  Invalid number.")
        elif choice == "0": break
        else: print("  [!]  Invalid option.")
        pause()


# -- Main Menu -----------------------------------------------------------------

def main():
    # Ensure DB & tables exist before anything else
    initialize_database()

    while True:
        clear()
        print(BANNER)
        choice = print_menu("🏠  Main Menu", [
            ("1", "👤  Student Management"),
            ("2", "📚  Course & Enrollment Management"),
            ("3", "📋  Attendance Management"),
            ("4", "📊  Reports & Analytics"),
            ("0", "🚪  Exit"),
        ])

        if   choice == "1": students_menu()
        elif choice == "2": courses_menu()
        elif choice == "3": attendance_menu()
        elif choice == "4": reports_menu()
        elif choice == "0":
            clear()
            print("\n  👋  Thank you for using the Attendance System. Goodbye!\n")
            sys.exit(0)
        else:
            print("  [!]  Invalid option. Please try again.")
            pause()


if __name__ == "__main__":
    main()
