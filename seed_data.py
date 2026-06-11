"""
seed_data.py - Populate the database with sample data for testing
Run once: python seed_data.py
"""

from database import initialize_database, get_connection
from datetime import date, timedelta
import random

def seed():
    initialize_database()
    conn   = get_connection()
    cursor = conn.cursor()

    # -- Students --------------------------------------------------------------
    students = [
        ("Alice Johnson",   "alice@college.edu",   "9876543210", "Computer Science"),
        ("Bob Smith",       "bob@college.edu",     "9876543211", "Mathematics"),
        ("Carol Williams",  "carol@college.edu",   "9876543212", "Computer Science"),
        ("David Brown",     "david@college.edu",   "9876543213", "Physics"),
        ("Eva Martinez",    "eva@college.edu",     "9876543214", "Computer Science"),
        ("Frank Lee",       "frank@college.edu",   "9876543215", "Mathematics"),
        ("Grace Patel",     "grace@college.edu",   "9876543216", "Physics"),
        ("Henry Wilson",    "henry@college.edu",   "9876543217", "Computer Science"),
    ]
    for s in students:
        try:
            cursor.execute(
                "INSERT INTO students (name, email, phone, department) VALUES (?,?,?,?)", s
            )
        except Exception:
            pass   # already seeded

    # -- Courses ---------------------------------------------------------------
    courses = [
        ("CS101", "Introduction to Programming", "Dr. Adams",    3),
        ("CS201", "Data Structures",              "Dr. Baker",    4),
        ("MA101", "Calculus I",                   "Prof. Clark",  3),
        ("PH101", "Physics Fundamentals",         "Prof. Davis",  3),
    ]
    for c in courses:
        try:
            cursor.execute(
                "INSERT INTO courses (course_code, course_name, instructor, credits) VALUES (?,?,?,?)", c
            )
        except Exception:
            pass

    conn.commit()

    # -- Enrollments -----------------------------------------------------------
    # Fetch IDs
    cursor.execute("SELECT student_id, department FROM students")
    all_students = cursor.fetchall()
    cursor.execute("SELECT course_id, course_code FROM courses")
    all_courses  = cursor.fetchall()

    course_map = {c["course_code"]: c["course_id"] for c in all_courses}

    for s in all_students:
        enroll_in = ["CS101"]          # everyone takes CS101
        if s["department"] == "Computer Science":
            enroll_in += ["CS201"]
        if s["department"] == "Mathematics":
            enroll_in += ["MA101"]
        if s["department"] == "Physics":
            enroll_in += ["PH101"]

        for code in enroll_in:
            if code in course_map:
                try:
                    cursor.execute(
                        "INSERT INTO enrollments (student_id, course_id) VALUES (?,?)",
                        (s["student_id"], course_map[code])
                    )
                except Exception:
                    pass

    conn.commit()

    # -- Attendance (last 30 days) ---------------------------------------------
    cursor.execute("""
        SELECT e.student_id, e.course_id
          FROM enrollments e
    """)
    enrollments = cursor.fetchall()

    today      = date.today()
    start_date = today - timedelta(days=29)

    statuses = ["Present", "Present", "Present", "Present", "Absent", "Late"]

    for day_offset in range(30):
        d = start_date + timedelta(days=day_offset)
        if d.weekday() >= 5:      # skip weekends
            continue
        for enr in enrollments:
            status  = random.choice(statuses)
            remarks = "Sick leave" if status == "Absent" and random.random() > 0.5 else None
            try:
                cursor.execute(
                    """INSERT INTO attendance (student_id, course_id, date, status, remarks)
                       VALUES (?,?,?,?,?)""",
                    (enr["student_id"], enr["course_id"], str(d), status, remarks)
                )
            except Exception:
                pass

    conn.commit()
    conn.close()
    print("[OK]  Sample data seeded successfully!")
    print("   Run  python main.py  to start the application.")


if __name__ == "__main__":
    seed()
