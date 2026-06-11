"""
students.py - Student registration and management operations
Student Attendance Management System
"""

from database import get_connection


# -- Helpers -------------------------------------------------------------------

def _print_students(rows):
    if not rows:
        print("\n  [!]  No students found.")
        return
    print(f"\n  {'ID':<5} {'Name':<25} {'Email':<30} {'Phone':<15} {'Department':<20} {'Enrolled On'}")
    print("  " + "-" * 100)
    for r in rows:
        print(f"  {r['student_id']:<5} {r['name']:<25} {r['email']:<30} {r['phone'] or '':<15} {r['department'] or '':<20} {r['enrolled_on']}")


# -- CRUD ----------------------------------------------------------------------

def register_student():
    """Register a new student."""
    print("\n  -- Register New Student --")
    name       = input("  Name       : ").strip()
    email      = input("  Email      : ").strip()
    phone      = input("  Phone      : ").strip()
    department = input("  Department : ").strip()

    if not name or not email:
        print("  [ERR]  Name and Email are required.")
        return

    conn   = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO students (name, email, phone, department) VALUES (?,?,?,?)",
            (name, email, phone or None, department or None)
        )
        conn.commit()
        print(f"  [OK]  Student '{name}' registered successfully. (ID: {cursor.lastrowid})")
    except Exception as e:
        print(f"  [ERR]  Error: {e}")
    finally:
        conn.close()


def view_all_students():
    """Display all registered students."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY name")
    _print_students(cursor.fetchall())
    conn.close()


def search_student():
    """Search student by name or email."""
    keyword = input("\n  Enter name or email to search: ").strip()
    conn    = get_connection()
    cursor  = conn.cursor()
    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ? OR email LIKE ? ORDER BY name",
        (f"%{keyword}%", f"%{keyword}%")
    )
    _print_students(cursor.fetchall())
    conn.close()


def update_student():
    """Update student information."""
    view_all_students()
    try:
        sid = int(input("\n  Enter Student ID to update: "))
    except ValueError:
        print("  [ERR]  Invalid ID.")
        return

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (sid,))
    student = cursor.fetchone()
    if not student:
        print("  [ERR]  Student not found.")
        conn.close()
        return

    print(f"\n  Updating student: {student['name']}  (leave blank to keep current value)")
    name       = input(f"  Name       [{student['name']}]      : ").strip() or student['name']
    email      = input(f"  Email      [{student['email']}]     : ").strip() or student['email']
    phone      = input(f"  Phone      [{student['phone'] or ''}]: ").strip() or student['phone']
    department = input(f"  Department [{student['department'] or ''}]: ").strip() or student['department']

    try:
        cursor.execute(
            "UPDATE students SET name=?, email=?, phone=?, department=? WHERE student_id=?",
            (name, email, phone, department, sid)
        )
        conn.commit()
        print(f"  [OK]  Student updated successfully.")
    except Exception as e:
        print(f"  [ERR]  Error: {e}")
    finally:
        conn.close()


def delete_student():
    """Delete a student record."""
    view_all_students()
    try:
        sid = int(input("\n  Enter Student ID to delete: "))
    except ValueError:
        print("  [ERR]  Invalid ID.")
        return

    confirm = input(f"  Are you sure you want to delete student ID {sid}? (yes/no): ").strip().lower()
    if confirm != "yes":
        print("  [i]   Deletion cancelled.")
        return

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE student_id = ?", (sid,))
    conn.commit()
    if cursor.rowcount:
        print(f"  [OK]  Student deleted (and all related enrollments/attendance removed).")
    else:
        print("  [ERR]  Student not found.")
    conn.close()
