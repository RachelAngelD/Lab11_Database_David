import sqlite3
from datetime import datetime


def init_attendance_db(db_name="attendance.db"):
    with sqlite3.connect(db_name) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL UNIQUE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                att_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
                UNIQUE(student_id, att_date),
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )
        """)
        conn.executemany(
            "INSERT OR IGNORE INTO students (full_name) VALUES (?)",
            [("Anna Reyes",), ("Carlos Dela Cruz",), ("Mika Santos",)]
        )
        conn.commit()


def get_student(conn, ident):
    if ident.isdigit():
        return conn.execute("SELECT student_id, full_name FROM students WHERE student_id = ?", (int(ident),)).fetchone()
    return conn.execute("SELECT student_id, full_name FROM students WHERE LOWER(full_name) = LOWER(?)", (ident.strip(),)).fetchone()


def mark_attendance(conn):
    student = get_student(conn, input("Enter student ID or full name: ").strip())
    if not student:
        print("Student not found.")
        return
    date_str = input("Enter date (YYYY-MM-DD, Enter for today): ").strip() or datetime.now().strftime("%Y-%m-%d")
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format.")
        return
    status = input("Enter status (Present / Absent): ").strip().capitalize()
    if status not in ("Present", "Absent"):
        print("Invalid status.")
        return
    with conn:
        conn.execute("""
            INSERT INTO attendance (student_id, att_date, status)
            VALUES (?, DATE(?), ?)
            ON CONFLICT(student_id, att_date) DO UPDATE SET status = excluded.status
        """, (student[0], date_str, status))
    print(f"Saved {status} for {student[1]} on {date_str}.")


def filter_by_student(conn):
    student = get_student(conn, input("Enter student ID or full name: ").strip())
    if not student:
        print("Student not found.")
        return
    rows = conn.execute("""
        SELECT DATE(att_date), status FROM attendance
        WHERE student_id = ? ORDER BY DATE(att_date) DESC
    """, (student[0],)).fetchall()
    print(f"\nRecords for {student[1]}:")
    for d, st in rows:
        print(f"  {d}: {st}")


def filter_by_date(conn):
    date_str = input("Enter date (YYYY-MM-DD): ").strip()
    rows = conn.execute("""
        SELECT s.full_name, a.status
        FROM attendance a JOIN students s ON a.student_id = s.student_id
        WHERE DATE(a.att_date) = DATE(?) ORDER BY s.full_name
    """, (date_str,)).fetchall()
    print(f"\nRecords on {date_str}:")
    for name, st in rows:
        print(f"  {name}: {st}")


def main():
    init_attendance_db()
    with sqlite3.connect("attendance.db") as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        while True:
            print("\n1. Mark Attendance | 2. Filter by Student | 3. Filter by Date | 4. Exit")
            c = input("Choice: ").strip()
            if c == "1":
                mark_attendance(conn)
            elif c == "2":
                filter_by_student(conn)
            elif c == "3":
                filter_by_date(conn)
            elif c == "4":
                break


if __name__ == "__main__":
    main()