
import sqlite3
from datetime import date


def connect_db():
    return sqlite3.connect("tutorflow.db")


def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    # Student records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            student_class TEXT,
            school TEXT,
            monthly_fees REAL,
            parent_phone TEXT
        )
    """)

    # Attendance records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            attendance_date TEXT,
            status TEXT,
            UNIQUE(student_id, attendance_date)
        )
    """)

    # Fee payment records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            amount REAL,
            payment_date TEXT,
            fee_month TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_student(name, age, student_class, school, fees, phone):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (name, age, student_class, school, monthly_fees, parent_phone)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, age, student_class, school, fees, phone))

    conn.commit()
    conn.close()


def get_students():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()
    conn.close()
    return students


def mark_attendance(student_id, attendance_date, status):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attendance
        (student_id, attendance_date, status)
        VALUES (?, ?, ?)
        ON CONFLICT(student_id, attendance_date)
        DO UPDATE SET status = excluded.status
    """, (student_id, attendance_date, status))

    conn.commit()
    conn.close()


def get_attendance(attendance_date):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT students.name, students.student_class,
               attendance.attendance_date, attendance.status
        FROM attendance
        JOIN students ON students.id = attendance.student_id
        WHERE attendance.attendance_date = ?
        ORDER BY students.name
    """, (attendance_date,))

    records = cursor.fetchall()
    conn.close()
    return records


def add_payment(student_id, amount, payment_date, fee_month):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO payments
        (student_id, amount, payment_date, fee_month)
        VALUES (?, ?, ?, ?)
    """, (student_id, amount, payment_date, fee_month))

    conn.commit()
    conn.close()


def get_payments(fee_month=None):
    conn = connect_db()
    cursor = conn.cursor()

    if fee_month:
        cursor.execute("""
            SELECT payments.id, students.name, payments.amount,
                   payments.payment_date, payments.fee_month
            FROM payments
            JOIN students ON students.id = payments.student_id
            WHERE payments.fee_month = ?
            ORDER BY payments.id DESC
        """, (fee_month,))
    else:
        cursor.execute("""
            SELECT payments.id, students.name, payments.amount,
                   payments.payment_date, payments.fee_month
            FROM payments
            JOIN students ON students.id = payments.student_id
            ORDER BY payments.id DESC
        """)

    records = cursor.fetchall()
    conn.close()
    return records

# Update existing student details
def update_student(student_id, name, age, student_class, school, fees, phone):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET name = ?, age = ?, student_class = ?,
            school = ?, monthly_fees = ?, parent_phone = ?
        WHERE id = ?
    """, (name, age, student_class, school, fees, phone, student_id))

    conn.commit()
    conn.close()


# Delete a student and their related records
def delete_student(student_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM attendance WHERE student_id = ?",
        (student_id,)
    )

    cursor.execute(
        "DELETE FROM payments WHERE student_id = ?",
        (student_id,)
    )

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

# Create examination marks table
def create_marks_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            exam_name TEXT,
            subject TEXT,
            marks_obtained REAL,
            total_marks REAL,
            exam_date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    conn.commit()
    conn.close()


# Add examination marks
def add_marks(student_id, exam_name, subject,
              obtained, total, exam_date):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO marks
        (student_id, exam_name, subject,
         marks_obtained, total_marks, exam_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        student_id, exam_name, subject,
        obtained, total, exam_date
    ))

    conn.commit()
    conn.close()


# Retrieve examination records
def get_marks(student_id=None):

    conn = connect_db()
    cursor = conn.cursor()

    if student_id is not None:
        cursor.execute("""
            SELECT marks.id, students.name,
                   marks.exam_name, marks.subject,
                   marks.marks_obtained,
                   marks.total_marks, marks.exam_date
            FROM marks
            JOIN students ON students.id = marks.student_id
            WHERE marks.student_id = ?
            ORDER BY marks.id DESC
        """, (student_id,))
    else:
        cursor.execute("""
            SELECT marks.id, students.name,
                   marks.exam_name, marks.subject,
                   marks.marks_obtained,
                   marks.total_marks, marks.exam_date
            FROM marks
            JOIN students ON students.id = marks.student_id
            ORDER BY marks.id DESC
        """)

    records = cursor.fetchall()
    conn.close()

    return records


# Delete an examination record
def delete_marks(mark_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM marks WHERE id = ?",
        (mark_id,)
    )

    conn.commit()
    conn.close()

def get_student_fee_summary(fee_month):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.id,
            s.name,
            s.student_class,
            s.monthly_fees,
            COALESCE(SUM(p.amount), 0)
        FROM students s
        LEFT JOIN payments p
            ON s.id = p.student_id
            AND p.fee_month = ?
        GROUP BY s.id
        ORDER BY s.name
    """, (fee_month,))

    records = cursor.fetchall()
    conn.close()
    return records


def get_fee_summary(fee_month):
    records = get_student_fee_summary(fee_month)

    total_expected = sum(r[3] or 0 for r in records)
    total_paid = sum(r[4] for r in records)
    total_pending = sum(
        max((r[3] or 0) - r[4], 0) for r in records
    )

    return total_expected, total_paid, total_pending
