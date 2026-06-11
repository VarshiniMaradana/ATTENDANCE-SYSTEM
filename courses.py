"""
courses.py - Course creation and enrollment management
Student Attendance Management System
"""

from database import get_connection


# -- Helpers -------------------------------------------------------------------

def _print_courses(rows):
    if not rows:
        print("\n  [!]  No courses found.")
        return
    print(f"\n  {'ID':<5} {'Code':<12} {'Course Name':<30} {'Instructor':<25} {'Credits'}")
    print("  " + "-" * 80)
    for r in rows:
        print(f"  {r['course_id']:<5} {r['course_code']:<12} {r['course_name']:<30} {r['instructor'] or '':<25} {r['credits']}")


# -- CRUD ----------------------------------------------------------------------

def create_course():
    """Create a new course."""
    print("\n  -- Create New Course --")
    code       = input("  Course Code  : ").strip().upper()
    name       = input("  Course Name  : ").strip()
    instructor = input("  Instructor   : ").strip()
    try:
        credits = int(input("  Credits [3]  : ").strip() or 3)
    except ValueError:
        credits = 3

    if not code or not name:
        print("  [ERR]  Code and Name are required.")
        return

    conn   = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO courses (course_code, course_name, instructor, credits) VALUES (?,?,?,?)",
            (code, name, instructor or None, credits)
        )
        conn.commit()
        print(f"  [OK]  Course '{name}' ({code}) created. (ID: {cursor.lastrowid})")
    except Exception as e:
        print(f"  [ERR]  Error: {e}")
    finally:
        conn.close()


def view_all_courses():
    """Display all courses."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses ORDER BY course_code")
    _print_courses(cursor.fetchall())
    conn.close()


def update_course():
    """Update course details."""
    view_all_courses()
    try:
        cid = int(input("\n  Enter Course ID to update: "))
    except ValueError:
        print("  [ERR]  Invalid ID.")
        return

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses WHERE course_id = ?", (cid,))
    course = cursor.fetchone()
    if not course:
        print("  [ERR]  Course not found.")
        conn.close()
        return

    print(f"\n  Updating: {course['course_name']}  (leave blank to keep current)")
    code       = input(f"  Code       [{course['course_code']}]   : ").strip().upper() or course['course_code']
    name       = input(f"  Name       [{course['course_name']}]   : ").strip() or course['course_name']
    instructor = input(f"  Instructor [{course['instructor'] or ''}]: ").strip() or course['instructor']
    credits_in = input(f"  Credits    [{course['credits']}]        : ").strip()
    credits    = int(credits_in) if credits_in.isdigit() else course['credits']

    try:
        cursor.execute(
            "UPDATE courses SET course_code=?, course_name=?, instructor=?, credits=? WHERE course_id=?",
            (code, name, instructor, credits, cid)
        )
        conn.commit()
        print("  [OK]  Course updated successfully.")
    except Exception as e:
        print(f"  [ERR]  Error: {e}")
    finally:
        conn.close()


def delete_course():
    """Delete a course."""
    view_all_courses()
    try:
        cid = int(input("\n  Enter Course ID to delete: "))
    except ValueError:
        print("  [ERR]  Invalid ID.")
        return

    confirm = input(f"  Delete course ID {cid}? This removes all related data. (yes/no): ").strip().lower()
    if confirm != "yes":
        print("  [i]   Deletion cancelled.")
        return

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM courses WHERE course_id = ?", (cid,))
    conn.commit()
    if cursor.rowcount:
        print("  [OK]  Course deleted.")
    else:
        print("  [ERR]  Course not found.")
    conn.close()


# -- Enrollment ----------------------------------------------------------------

def enroll_student():
    """Enroll a student in a course."""
    print("\n  -- Enroll Student in Course --")

    # Show students
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT student_id, name, department FROM students ORDER BY name")
    students = cursor.fetchall()
    if not students:
        print("  [!]  No students registered yet.")
        conn.close()
        return
    print(f"\n  {'ID':<5} {'Name':<25} {'Department'}")
    print("  " + "-" * 50)
    for s in students:
        print(f"  {s['student_id']:<5} {s['name']:<25} {s['department'] or ''}")

    try:
        sid = int(input("\n  Student ID: "))
    except ValueError:
        print("  [ERR]  Invalid ID.")
        conn.close()
        return

    # Show courses
    cursor.execute("SELECT course_id, course_code, course_name FROM courses ORDER BY course_code")
    courses = cursor.fetchall()
    if not courses:
        print("  [!]  No courses available yet.")
        conn.close()
        return
    print(f"\n  {'ID':<5} {'Code':<12} {'Course Name'}")
    print("  " + "-" * 50)
    for c in courses:
        print(f"  {c['course_id']:<5} {c['course_code']:<12} {c['course_name']}")

    try:
        cid = int(input("\n  Course ID: "))
    except ValueError:
        print("  [ERR]  Invalid ID.")
        conn.close()
        return

    try:
        cursor.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (?,?)",
            (sid, cid)
        )
        conn.commit()
        print("  [OK]  Student enrolled successfully.")
    except Exception as e:
        print(f"  [ERR]  Error: {e}")
    finally:
        conn.close()


def view_enrollments():
    """View all enrollments with student and course details."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT e.enrollment_id,
               s.name         AS student_name,
               s.department,
               c.course_code,
               c.course_name,
               c.instructor,
               e.enrolled_on
          FROM enrollments e
          INNER JOIN students s ON s.student_id = e.student_id
          INNER JOIN courses  c ON c.course_id  = e.course_id
         ORDER BY s.name, c.course_code
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("\n  [!]  No enrollments found.")
        return

    print(f"\n  {'#':<5} {'Student':<25} {'Dept':<15} {'Code':<10} {'Course':<30} {'Instructor':<20} {'Enrolled On'}")
    print("  " + "-" * 115)
    for r in rows:
        print(f"  {r['enrollment_id']:<5} {r['student_name']:<25} {r['department'] or '':<15} "
              f"{r['course_code']:<10} {r['course_name']:<30} {r['instructor'] or '':<20} {r['enrolled_on']}")
