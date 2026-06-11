"""
reports.py - Attendance analytics and reports
Student Attendance Management System

Reports included:
  1. Attendance percentage per student per course
  2. Students below 75% attendance (warning list)
  3. Course-wise attendance summary
  4. Daily attendance summary
  5. Absent-student report
  6. Monthly attendance summary
"""

from database import get_connection


# -----------------------------------------------------------------------------
# 1. Attendance Percentage (student + course)
# -----------------------------------------------------------------------------

def attendance_percentage():
    """Show attendance % for every student–course pair."""
    print("\n  -- Attendance Percentage Report --")
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.student_id,
               s.name                     AS student,
               s.department,
               c.course_code,
               c.course_name,
               COUNT(a.attendance_id)                                          AS total_classes,
               SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END)          AS present,
               SUM(CASE WHEN a.status = 'Absent'  THEN 1 ELSE 0 END)          AS absent,
               SUM(CASE WHEN a.status = 'Late'    THEN 1 ELSE 0 END)          AS late,
               ROUND(
                   100.0 * SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END)
                   / COUNT(a.attendance_id), 2
               )                                                               AS percentage
          FROM enrollments e
          INNER JOIN students  s ON s.student_id = e.student_id
          INNER JOIN courses   c ON c.course_id  = e.course_id
          LEFT  JOIN attendance a
                  ON a.student_id = e.student_id AND a.course_id = e.course_id
         GROUP BY e.student_id, e.course_id
         ORDER BY s.name, c.course_code
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("\n  [!]  No data available.")
        return

    print(f"\n  {'Student':<25} {'Dept':<15} {'Code':<10} {'Course':<28} {'Total':<7} {'Pres':<6} {'Abs':<6} {'Late':<6} {'%'}")
    print("  " + "-" * 115)
    for r in rows:
        pct = r['percentage'] if r['percentage'] is not None else 0.0
        flag = " [!] " if pct < 75 else ""
        print(f"  {r['student']:<25} {r['department'] or '':<15} {r['course_code']:<10} "
              f"{r['course_name']:<28} {r['total_classes']:<7} {r['present']:<6} {r['absent']:<6} "
              f"{r['late']:<6} {pct:.2f}%{flag}")


# -----------------------------------------------------------------------------
# 2. Students below 75% (warning list)
# -----------------------------------------------------------------------------

def below_threshold_report(threshold: float = 75.0):
    """Report students whose attendance is below the given threshold."""
    print(f"\n  -- Students Below {threshold}% Attendance --")
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.name                     AS student,
               s.email,
               s.department,
               c.course_code,
               c.course_name,
               COUNT(a.attendance_id)     AS total_classes,
               ROUND(
                   100.0 * SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END)
                   / COUNT(a.attendance_id), 2
               )                          AS percentage
          FROM enrollments e
          INNER JOIN students  s ON s.student_id = e.student_id
          INNER JOIN courses   c ON c.course_id  = e.course_id
          LEFT  JOIN attendance a
                  ON a.student_id = e.student_id AND a.course_id = e.course_id
         GROUP BY e.student_id, e.course_id
        HAVING percentage IS NOT NULL AND percentage < ?
         ORDER BY percentage ASC, s.name
    """, (threshold,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print(f"\n  [OK]  All students are above {threshold}% attendance.")
        return

    print(f"\n  {'Student':<25} {'Email':<30} {'Dept':<15} {'Code':<10} {'Course':<28} {'Classes':<9} {'%'}")
    print("  " + "-" * 125)
    for r in rows:
        pct = r['percentage'] if r['percentage'] is not None else 0.0
        print(f"  {r['student']:<25} {r['email']:<30} {r['department'] or '':<15} {r['course_code']:<10} "
              f"{r['course_name']:<28} {r['total_classes']:<9} [!]  {pct:.2f}%")


# -----------------------------------------------------------------------------
# 3. Course-wise Attendance Report
# -----------------------------------------------------------------------------

def course_wise_report():
    """Show aggregate attendance statistics for each course."""
    print("\n  -- Course-wise Attendance Summary --")
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.course_code,
               c.course_name,
               c.instructor,
               COUNT(DISTINCT e.student_id)                                    AS enrolled,
               COUNT(a.attendance_id)                                          AS total_records,
               SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END)          AS present,
               SUM(CASE WHEN a.status = 'Absent'  THEN 1 ELSE 0 END)          AS absent,
               SUM(CASE WHEN a.status = 'Late'    THEN 1 ELSE 0 END)          AS late,
               ROUND(
                   100.0 * SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END)
                   / NULLIF(COUNT(a.attendance_id), 0), 2
               )                                                               AS avg_pct
          FROM courses c
          LEFT JOIN enrollments e ON e.course_id = c.course_id
          LEFT JOIN attendance  a ON a.course_id = c.course_id
         GROUP BY c.course_id
         ORDER BY c.course_code
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("\n  [!]  No data available.")
        return

    print(f"\n  {'Code':<12} {'Course':<30} {'Instructor':<22} {'Enrolled':<10} {'Records':<9} {'Pres':<7} {'Abs':<7} {'Late':<7} {'Avg %'}")
    print("  " + "-" * 115)
    for r in rows:
        pct = r['avg_pct'] if r['avg_pct'] is not None else 0.0
        print(f"  {r['course_code']:<12} {r['course_name']:<30} {r['instructor'] or '':<22} "
              f"{r['enrolled']:<10} {r['total_records']:<9} {r['present'] or 0:<7} {r['absent'] or 0:<7} "
              f"{r['late'] or 0:<7} {pct:.2f}%")


# -----------------------------------------------------------------------------
# 4. Daily Attendance Summary
# -----------------------------------------------------------------------------

def daily_summary():
    """Summary of attendance for a specific date."""
    date_str = input("\n  Enter date (YYYY-MM-DD): ").strip()
    if not date_str:
        print("  [ERR]  Date is required.")
        return

    print(f"\n  -- Daily Attendance Summary for {date_str} --")
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.course_code,
               c.course_name,
               COUNT(a.attendance_id)                                   AS total,
               SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END)   AS present,
               SUM(CASE WHEN a.status = 'Absent'  THEN 1 ELSE 0 END)   AS absent,
               SUM(CASE WHEN a.status = 'Late'    THEN 1 ELSE 0 END)   AS late,
               ROUND(
                   100.0 * SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END)
                   / COUNT(a.attendance_id), 2
               )                                                        AS pct
          FROM attendance a
          INNER JOIN courses c ON c.course_id = a.course_id
         WHERE a.date = ?
         GROUP BY a.course_id
         ORDER BY c.course_code
    """, (date_str,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print(f"\n  [!]  No attendance records found for {date_str}.")
        return

    print(f"\n  {'Code':<12} {'Course':<30} {'Total':<7} {'Present':<9} {'Absent':<8} {'Late':<7} {'%'}")
    print("  " + "-" * 80)
    for r in rows:
        pct = r['pct'] if r['pct'] is not None else 0.0
        print(f"  {r['course_code']:<12} {r['course_name']:<30} {r['total']:<7} "
              f"{r['present']:<9} {r['absent']:<8} {r['late']:<7} {pct:.2f}%")


# -----------------------------------------------------------------------------
# 5. Absent Student Report
# -----------------------------------------------------------------------------

def absent_students_report():
    """List students who were absent on a given date (optionally filtered by course)."""
    date_str = input("\n  Enter date (YYYY-MM-DD): ").strip()
    if not date_str:
        print("  [ERR]  Date is required.")
        return

    conn   = get_connection()
    cursor = conn.cursor()

    # Optional course filter
    cursor.execute("SELECT course_id, course_code, course_name FROM courses ORDER BY course_code")
    courses = cursor.fetchall()
    if courses:
        print(f"\n  {'ID':<5} {'Code':<12} {'Course Name'}")
        print("  " + "-" * 45)
        for c in courses:
            print(f"  {c['course_id']:<5} {c['course_code']:<12} {c['course_name']}")
    cid_input = input("\n  Filter by Course ID (blank = all courses): ").strip()

    query  = """
        SELECT s.name AS student, s.email, s.department, c.course_code, c.course_name, a.remarks
          FROM attendance a
          INNER JOIN students s ON s.student_id = a.student_id
          INNER JOIN courses  c ON c.course_id  = a.course_id
         WHERE a.status = 'Absent' AND a.date = ?
    """
    params = [date_str]
    if cid_input.isdigit():
        query += " AND a.course_id = ?"
        params.append(int(cid_input))
    query += " ORDER BY c.course_code, s.name"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    print(f"\n  -- Absent Students on {date_str} --")
    if not rows:
        print("  [OK]  No absent students found.")
        return

    print(f"\n  {'Student':<25} {'Email':<30} {'Dept':<15} {'Code':<10} {'Course':<28} {'Remarks'}")
    print("  " + "-" * 115)
    for r in rows:
        print(f"  {r['student']:<25} {r['email']:<30} {r['department'] or '':<15} "
              f"{r['course_code']:<10} {r['course_name']:<28} {r['remarks'] or ''}")


# -----------------------------------------------------------------------------
# 6. Monthly Attendance Summary
# -----------------------------------------------------------------------------

def monthly_summary():
    """Month-wise attendance summary for a given year-month."""
    month_str = input("\n  Enter Year-Month (YYYY-MM): ").strip()
    if len(month_str) != 7 or month_str[4] != "-":
        print("  [ERR]  Invalid format. Use YYYY-MM (e.g. 2025-01).")
        return

    print(f"\n  -- Monthly Attendance Summary — {month_str} --")
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.name          AS student,
               s.department,
               c.course_code,
               c.course_name,
               COUNT(a.attendance_id)                                          AS classes,
               SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END)          AS present,
               SUM(CASE WHEN a.status = 'Absent'  THEN 1 ELSE 0 END)          AS absent,
               SUM(CASE WHEN a.status = 'Late'    THEN 1 ELSE 0 END)          AS late,
               ROUND(
                   100.0 * SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END)
                   / COUNT(a.attendance_id), 2
               )                                                               AS pct
          FROM attendance a
          INNER JOIN students s ON s.student_id = a.student_id
          INNER JOIN courses  c ON c.course_id  = a.course_id
         WHERE STRFTIME('%Y-%m', a.date) = ?
         GROUP BY a.student_id, a.course_id
         ORDER BY s.name, c.course_code
    """, (month_str,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print(f"\n  [!]  No attendance data for {month_str}.")
        return

    print(f"\n  {'Student':<25} {'Dept':<15} {'Code':<10} {'Course':<28} {'Classes':<9} {'Pres':<6} {'Abs':<6} {'Late':<6} {'%'}")
    print("  " + "-" * 115)
    for r in rows:
        pct  = r['pct'] if r['pct'] is not None else 0.0
        flag = " [!] " if pct < 75 else ""
        print(f"  {r['student']:<25} {r['department'] or '':<15} {r['course_code']:<10} "
              f"{r['course_name']:<28} {r['classes']:<9} {r['present']:<6} {r['absent']:<6} "
              f"{r['late']:<6} {pct:.2f}%{flag}")
