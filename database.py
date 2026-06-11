"""
database.py - Database connection and schema initialization
Student Attendance Management System
"""

import sqlite3
import os

DB_NAME = "attendance_system.db"


def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row          # Access columns by name
    conn.execute("PRAGMA foreign_keys = ON") # Enable FK enforcement
    return conn


def initialize_database():
    """Creates all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # -- students --------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL,
            email        TEXT    UNIQUE NOT NULL,
            phone        TEXT,
            department   TEXT,
            enrolled_on  TEXT    DEFAULT (DATE('now'))
        )
    """)

    # -- courses ---------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code  TEXT    UNIQUE NOT NULL,
            course_name  TEXT    NOT NULL,
            instructor   TEXT,
            credits      INTEGER DEFAULT 3
        )
    """)

    # -- enrollments -----------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id    INTEGER NOT NULL,
            course_id     INTEGER NOT NULL,
            enrolled_on   TEXT    DEFAULT (DATE('now')),
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (course_id)  REFERENCES courses(course_id)   ON DELETE CASCADE,
            UNIQUE (student_id, course_id)
        )
    """)

    # -- attendance ------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id    INTEGER NOT NULL,
            course_id     INTEGER NOT NULL,
            date          TEXT    NOT NULL,
            status        TEXT    NOT NULL CHECK(status IN ('Present','Absent','Late')),
            remarks       TEXT,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (course_id)  REFERENCES courses(course_id)   ON DELETE CASCADE,
            UNIQUE (student_id, course_id, date)
        )
    """)

    conn.commit()
    conn.close()
    print("[OK] Database initialized successfully.")
