# 🎓 Student Attendance Management System

A **menu-driven Python + SQLite** application for tracking student attendance,
managing courses/enrollments, and generating insightful reports.

---

## 📂 Project Structure

```
project/
│
├── main.py          # 🚀 Entry point — hierarchical menu-driven UI
├── database.py      # 🗄️  DB connection + schema (CREATE TABLE)
├── students.py      # 👤 Student CRUD operations
├── courses.py       # 📚 Course CRUD + enrollment management
├── attendance.py    # 📋 Mark & view attendance
├── reports.py       # 📊 All report types
├── seed_data.py     # 🌱 Populate demo data (run once)
└── attendance_system.db  # Auto-created SQLite database
```

---

## 🗄️ Database Schema

```
students      → student_id, name, email, phone, department, enrolled_on
courses       → course_id, course_code, course_name, instructor, credits
enrollments   → enrollment_id, student_id*, course_id*, enrolled_on
attendance    → attendance_id, student_id*, course_id*, date, status, remarks
```

**Relationships:**
- `enrollments` links `students` ↔ `courses` (many-to-many)
- `attendance` records per `student` per `course` per `date`
- FK constraints with `CASCADE DELETE` maintain data integrity

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+ (uses `list[tuple]` type hints)
- No external libraries required — only standard library + `sqlite3`

### 1. Run the app directly
```bash
python main.py
```
The database and all tables are auto-created on first launch.

### 2. (Optional) Load sample data first
```bash
python seed_data.py   # Seeds 8 students, 4 courses, 30 days of attendance
python main.py
```

---

## 🧭 Menu Structure

```
Main Menu
├── 1. 👤 Student Management
│   ├── Register new student
│   ├── View all students
│   ├── Search student
│   ├── Update student info
│   └── Delete student
│
├── 2. 📚 Course & Enrollment Management
│   ├── Create new course
│   ├── View all courses
│   ├── Update course
│   ├── Delete course
│   ├── Enroll student in course
│   └── View all enrollments
│
├── 3. 📋 Attendance Management
│   ├── Mark daily attendance  (P/A/L per student)
│   └── View attendance history (with filters)
│
└── 4. 📊 Reports & Analytics
    ├── Attendance % (student + course)
    ├── Students below 75%  ⚠️
    ├── Course-wise attendance report
    ├── Daily attendance summary
    ├── Absent students report
    ├── Monthly attendance summary
    └── Custom threshold report
```

---

## 📊 Reports Overview

| Report | SQL Concepts Used |
|--------|------------------|
| Attendance % per student/course | `LEFT JOIN`, `COUNT()`, `SUM(CASE WHEN...)`, `GROUP BY` |
| Below 75% warning list | `HAVING`, aggregate filter |
| Course-wise summary | `LEFT JOIN`, `COUNT(DISTINCT)`, `NULLIF` |
| Daily summary | `WHERE date = ?`, `GROUP BY` |
| Absent student report | `WHERE status = 'Absent'`, optional course filter |
| Monthly summary | `STRFTIME('%Y-%m', date)` |

---

## 🔑 SQL Concepts Practiced

- `INSERT`, `UPDATE`, `DELETE`, `SELECT`
- `INNER JOIN` and `LEFT JOIN`
- `COUNT()`, `SUM()`, `ROUND()`, `NULLIF()`
- `GROUP BY` and `HAVING`
- `ON CONFLICT ... DO UPDATE` (upsert)
- `PRAGMA foreign_keys = ON`
- `STRFTIME()` for date filtering
- Subqueries and parameterised queries

---

## 📝 Attendance Status Codes

| Code | Meaning |
|------|---------|
| P    | Present |
| A    | Absent  |
| L    | Late (counted as present for % calculation) |

> ⚠️ Students with attendance **below 75%** are flagged in reports.

---

## 🛡️ Data Integrity

- Unique constraint on `(student_id, course_id, date)` prevents duplicate attendance entries
- Unique constraint on `(student_id, course_id)` in enrollments
- `ON DELETE CASCADE` removes orphaned records automatically
- All user inputs are parameterised — **SQL injection-safe**
