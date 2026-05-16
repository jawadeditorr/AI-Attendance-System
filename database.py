"""
database.py - Backend: All database operations using SQLite.
Handles students table and attendance table.
No GUI code here - pure logic only.
"""

import sqlite3
import csv
import os
from datetime import datetime, date

# Path to the SQLite database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "attendance.db")


def get_connection():
    """Create and return a database connection."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    return conn


def init_db():
    """Initialize the database and create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date DATE NOT NULL,
            time TIME NOT NULL,
            status TEXT NOT NULL DEFAULT 'Present',
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            UNIQUE(student_id, date)
        )
    ''')

    conn.commit()
    conn.close()
    print("[INFO] Database initialized successfully.")


# ==================== STUDENT OPERATIONS ====================

def add_student(name, roll_number, department):
    """Add a new student to the database. Returns student_id or None if duplicate."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO students (name, roll_number, department) VALUES (?, ?, ?)",
            (name, roll_number, department)
        )
        conn.commit()
        student_id = cursor.lastrowid
        conn.close()
        return student_id
    except sqlite3.IntegrityError:
        conn.close()
        return None


def get_all_students():
    """Return all students as a list of tuples."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT student_id, name, roll_number, department FROM students ORDER BY name")
    students = cursor.fetchall()
    conn.close()
    return students


def get_student_by_name(name):
    """Find a student by exact name match."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE name = ?", (name,))
    student = cursor.fetchone()
    conn.close()
    return student


def delete_student(student_id):
    """Delete a student and their attendance records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
    cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()


# ==================== ATTENDANCE OPERATIONS ====================

def mark_attendance(student_id, status="Present"):
    """
    Mark attendance for a student today.
    Returns True if marked, False if already marked today.
    """
    conn = get_connection()
    cursor = conn.cursor()
    today = date.today().isoformat()
    now = datetime.now().strftime("%H:%M:%S")
    try:
        cursor.execute(
            "INSERT INTO attendance (student_id, date, time, status) VALUES (?, ?, ?, ?)",
            (student_id, today, now, status)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


def get_attendance_records(date_filter=None):
    """
    Get attendance records, optionally filtered by date.
    Returns list of tuples: (id, name, roll_number, department, date, time, status)
    """
    conn = get_connection()
    cursor = conn.cursor()

    query = '''
        SELECT a.attendance_id, s.name, s.roll_number, s.department,
               a.date, a.time, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
    '''

    if date_filter:
        query += " WHERE a.date = ? ORDER BY a.time"
        cursor.execute(query, (date_filter,))
    else:
        query += " ORDER BY a.date DESC, a.time DESC"
        cursor.execute(query)

    records = cursor.fetchall()
    conn.close()
    return records


def export_to_csv(filepath, date_filter=None):
    """Export attendance records to a CSV file."""
    records = get_attendance_records(date_filter)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Name", "Roll Number", "Department", "Date", "Time", "Status"])
        writer.writerows(records)
    return len(records)
