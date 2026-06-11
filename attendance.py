"""
attendance.py - Daily attendance marking and history
Student Attendance Management System
"""

from datetime import date
from database import get_connection


# -- Mark Attendance -----------------------------------------------------------

def mark_attendance():
    """Mark attendance for all enrolled students of a course on a given date."""
    print("\n  -- Mark Attendance --")

    conn   = get_connection()
    cursor = conn.cursor()

    # Choose course
    cursor.execute("SELECT course_id, course_code, course_name FROM courses ORDER BY course_code")
    courses = cursor.fetchall()
    if not courses:
        print("  [!]  No courses found. Please create a course first.")
        conn.close()
        return

    print(f"\n  {'ID':<5} {'Code':<12} {'Course Name'}")
    print("  " + "-" * 50)
    for c in courses:
        print(f"  {c['course_id']:<5} {c['course_code']:<12} {c['course_name']}")

    try:
        cid = int(input("\n  Select Course ID: "))
    except ValueError:
        print("  [ERR]  Invalid input.")
        conn.close()
        return

    # Date input
    date_str = input(f"  Date (YYYY-MM-DD) [today={date.today()}]: ").strip()
    if not date_str:
        date_str = str(date.today())

    # Validate date format
    try:
        date.fromisoformat(date_str)
    except ValueError:
        print("  [ERR]  Invalid date format.")
        conn.close()
        return

    # Fetch enrolled students for this course
    cursor.execute("""
        SELECT s.student_id, s.name
          FROM enrollments e
          INNER JOIN students s ON s.student_id = e.student_id
         WHERE e.course_id = ?
         ORDER BY s.name
    """, (cid,))
    students = cursor.fetchall()

    if not students:
        print("  [!]  No students enrolled in this course.")
        conn.close()
        return

    print(f"\n  Marking attendance for {len(students)} student(s) | Date: {date_str}")
    print("  Options: P = Present  |  A = Absent  |  L = Late\n")

    records = []
    for s in students:
        while True:
            raw = input(f"  {s['name']:<30} [P/A/L]: ").strip().upper()
            if raw in ("P", "A", "L"):
                status  = {"P": "Present", "A": "Absent", "L": "Late"}[raw]
                remarks = ""
                if status in ("Absent", "Late"):
                    remarks = input(f"    Remarks (optional): ").strip()
                records.append((s['student_id'], cid, date_str, status, remarks or None))
                break
            print("  [!]  Please enter P, A, or L.")

    # Insert / replace
    saved = 0
    skipped = 0
    for rec in records:
        try:
            cursor.execute(
                """INSERT INTO attendance (student_id, course_id, date, status, remarks)
                   VALUES (?,?,?,?,?)
                   ON CONFLICT(student_id, course_id, date) DO UPDATE
                   SET status=excluded.status, remarks=excluded.remarks""",
                rec
            )
            saved += 1
        except Exception as e:
            print(f"  [!]  Skipped {rec[0]}: {e}")
            skipped += 1

    conn.commit()
    conn.close()
    print(f"\n  [OK]  Attendance saved — {saved} record(s) saved, {skipped} skipped.")


# -- View History --------------------------------------------------------------

def view_attendance_history():
    """View attendance history with optional filters."""
    print("\n  -- Attendance History --")

    conn   = get_connection()
    cursor = conn.cursor()

    student_filter = input("  Filter by Student ID (blank = all): ").strip()
    course_filter  = input("  Filter by Course ID  (blank = all): ").strip()
    from_date      = input("  From Date (YYYY-MM-DD, blank = all): ").strip()
    to_date        = input("  To   Date (YYYY-MM-DD, blank = all): ").strip()

    query  = """
        SELECT a.date, s.name AS student, c.course_code, c.course_name,
               a.status, a.remarks
          FROM attendance a
          INNER JOIN students s ON s.student_id = a.student_id
          INNER JOIN courses  c ON c.course_id  = a.course_id
         WHERE 1=1
    """
    params = []
    if student_filter.isdigit():
        query += " AND a.student_id = ?"
        params.append(int(student_filter))
    if course_filter.isdigit():
        query += " AND a.course_id = ?"
        params.append(int(course_filter))
    if from_date:
        query += " AND a.date >= ?"
        params.append(from_date)
    if to_date:
        query += " AND a.date <= ?"
        params.append(to_date)
    query += " ORDER BY a.date DESC, s.name"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("\n  [!]  No attendance records found.")
        return

    print(f"\n  {'Date':<12} {'Student':<25} {'Code':<10} {'Course':<28} {'Status':<10} {'Remarks'}")
    print("  " + "-" * 105)
    for r in rows:
        status_icon = {"Present": "[OK]", "Absent": "[ERR]", "Late": "[LATE]"}.get(r['status'], "")
        print(f"  {r['date']:<12} {r['student']:<25} {r['course_code']:<10} {r['course_name']:<28} "
              f"{status_icon} {r['status']:<8} {r['remarks'] or ''}")
