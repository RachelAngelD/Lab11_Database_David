import sqlite3


def init_db(db_name="enrollment_tracker.db"):
    with sqlite3.connect(db_name) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL UNIQUE
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS enrollments (
                enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                UNIQUE(student_id, course_id),
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
            )
        """)
        cursor.executemany(
            "INSERT OR IGNORE INTO students (full_name) VALUES (?)",
            [
                ("Anna Reyes",), ("Carlos Dela Cruz",), ("Mika Santos",),
                ("Liam Mendoza",), ("Sofia Bautista",), ("Noah Villanueva",),
                ("Chloe Ramos",), ("Ethan Aquino",), ("Isabella Cruz",),
                ("Lucas Navarro",)
            ]
        )
        cursor.executemany(
            "INSERT OR IGNORE INTO courses (course_code, title) VALUES (?, ?)",
            [
                ("ECE 301", "Signals and Systems"),
                ("ECE 305", "Microprocessors"),
                ("CS 101", "Data Structures and Algorithms"),
                ("MATH 204", "Differential Equations"),
                ("PHYS 102", "Electromagnetism")
            ]
        )
        cursor.executemany(
            "INSERT OR IGNORE INTO enrollments (student_id, course_id) VALUES (?, ?)",
            [
                (1, 1), (1, 2), (1, 3), (2, 1), (2, 4),
                (2, 5), (3, 2), (3, 3), (3, 4), (4, 1),
                (4, 5), (5, 3), (5, 4), (6, 2), (7, 1)
            ]
        )
        conn.commit()


def show_courses(conn):
    rows = conn.execute("SELECT course_id, course_code, title FROM courses ORDER BY course_id").fetchall()
    print("\nAvailable Courses:")
    for cid, code, title in rows:
        print(f"  [{cid}] {code} - {title}")


def register_and_enroll(conn):
    full_name = input("Enter student full name: ").strip()
    if not full_name:
        print("Warning: Student name cannot be empty.")
        return
    show_courses(conn)
    course_ids = [int(x.strip()) for x in input("Enter course IDs (comma-separated): ").split(",") if x.strip().isdigit()]
    if not course_ids:
        print("Warning: No valid course IDs provided.")
        return
    with conn:
        conn.execute("INSERT OR IGNORE INTO students (full_name) VALUES (?)", (full_name,))
        student_id = conn.execute("SELECT student_id FROM students WHERE full_name = ?", (full_name,)).fetchone()[0]
        for cid in course_ids:
            course = conn.execute("SELECT course_code FROM courses WHERE course_id = ?", (cid,)).fetchone()
            if not course:
                print(f"Warning: Course ID {cid} does not exist.")
                continue
            exists = conn.execute(
                "SELECT 1 FROM enrollments WHERE student_id = ? AND course_id = ?",
                (student_id, cid)
            ).fetchone()
            if exists:
                print(f"Warning: '{full_name}' is already enrolled in {course[0]}.")
            else:
                conn.execute("INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)", (student_id, cid))
                print(f"Enrolled '{full_name}' in {course[0]}.")


def list_courses_for_student(conn):
    name = input("Enter student full name: ").strip()
    rows = conn.execute("""
        SELECT c.course_code, c.title
        FROM enrollments e
        JOIN students s ON e.student_id = s.student_id
        JOIN courses c ON e.course_id = c.course_id
        WHERE s.full_name LIKE ?
        ORDER BY c.course_code
    """, (f"%{name}%",)).fetchall()
    print(f"\nCourses for '{name}':")
    for code, title in rows or [("None", "No enrollments found")]:
        print(f"  - {code}: {title}")


def list_students_in_course(conn):
    show_courses(conn)
    cid_str = input("Enter course ID: ").strip()
    if not cid_str.isdigit():
        print("Invalid course ID.")
        return
    rows = conn.execute("""
        SELECT s.full_name
        FROM enrollments e
        JOIN students s ON e.student_id = s.student_id
        WHERE e.course_id = ?
        ORDER BY s.full_name
    """, (int(cid_str),)).fetchall()
    print(f"\nStudents in Course ID {cid_str}:")
    for (full_name,) in rows or [("No students enrolled",)]:
        print(f"  - {full_name}")


def main():
    init_db()
    with sqlite3.connect("enrollment_tracker.db") as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        while True:
            print("\n1. Register & Enroll | 2. Courses by Student | 3. Students by Course | 4. Exit")
            choice = input("Choice: ").strip()
            if choice == "1":
                register_and_enroll(conn)
            elif choice == "2":
                list_courses_for_student(conn)
            elif choice == "3":
                list_students_in_course(conn)
            elif choice == "4":
                break


if __name__ == "__main__":
    main()