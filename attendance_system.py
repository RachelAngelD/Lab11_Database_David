
import sqlite3
from datetime import datetime, date

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE
)
""")

# Create attendance table
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    UNIQUE(student_id, attendance_date)
)
""")

# Sample students
students = [
    ("Anna Reyes",),
    ("Carlos Dela Cruz",),
    ("Mika Santos",),
    ("John Garcia",),
    ("Sofia Cruz",)
]

cursor.executemany(
    "INSERT OR IGNORE INTO students (full_name) VALUES (?)",
    students
)

conn.commit()


# Display students
def show_students():
    cursor.execute("SELECT * FROM students")
    print("\nSTUDENT LIST")

    for student in cursor.fetchall():
        print(student)


# Record attendance
def record_attendance():
    show_students()

    try:
        student_id = int(input("\nEnter student ID: "))
        attendance_date = input("Enter date (YYYY-MM-DD): ")

        # Validate date
        datetime.strptime(attendance_date, "%Y-%m-%d")

        status = input("Enter status (Present/Absent): ").strip().capitalize()

        if status not in ["Present", "Absent"]:
            print("Invalid attendance status.")
            return

        cursor.execute("""
        INSERT INTO attendance
        (student_id, attendance_date, status)
        VALUES (?, ?, ?)
        """, (student_id, attendance_date, status))

        conn.commit()
        print("Attendance successfully recorded!")

    except ValueError:
        print("Invalid student ID or date format.")

    except sqlite3.IntegrityError:
        print("Student not found or attendance already recorded for this date.")


# View attendance by student
def view_by_student():
    try:
        student_id = int(input("Enter student ID: "))

        cursor.execute("""
        SELECT students.full_name,
               attendance.attendance_date,
               attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.student_id
        WHERE students.student_id = ?
        ORDER BY attendance.attendance_date
        """, (student_id,))

        results = cursor.fetchall()

        print("\nATTENDANCE RECORDS")
        for row in results:
            print(row)

        if not results:
            print("No attendance records found.")

    except ValueError:
        print("Invalid student ID.")


# View attendance by date using DATE()
def view_by_date():
    attendance_date = input("Enter date (YYYY-MM-DD): ")

    try:
        datetime.strptime(attendance_date, "%Y-%m-%d")

        cursor.execute("""
        SELECT students.full_name, attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.student_id
        WHERE DATE(attendance.attendance_date) = DATE(?)
        """, (attendance_date,))

        results = cursor.fetchall()

        print("\nATTENDANCE FOR", attendance_date)

        for row in results:
            print(row[0], "-", row[1])

        if not results:
            print("No attendance records found.")

    except ValueError:
        print("Invalid date format.")


# Display attendance summary
def attendance_summary():
    cursor.execute("""
    SELECT students.full_name,
           SUM(CASE WHEN attendance.status = 'Present' THEN 1 ELSE 0 END),
           SUM(CASE WHEN attendance.status = 'Absent' THEN 1 ELSE 0 END)
    FROM students
    LEFT JOIN attendance
    ON students.student_id = attendance.student_id
    GROUP BY students.student_id
    """)

    print("\nATTENDANCE SUMMARY")
    print("Name | Present | Absent")

    for row in cursor.fetchall():
        print(row)


# Main menu
while True:
    print("\n===== ATTENDANCE RECORDING SYSTEM =====")
    print("1. Show Students")
    print("2. Record Attendance")
    print("3. View Attendance by Student")
    print("4. View Attendance by Date")
    print("5. Attendance Summary")
    print("6. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        show_students()
    elif choice == "2":
        record_attendance()
    elif choice == "3":
        view_by_student()
    elif choice == "4":
        view_by_date()
    elif choice == "5":
        attendance_summary()
    elif choice == "6":
        break
    else:
        print("Invalid choice.")

conn.close()
