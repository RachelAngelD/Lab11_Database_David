
import sqlite3

conn = sqlite3.connect("enrollment.db")
cursor = conn.cursor()

# Create tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL UNIQUE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id INTEGER,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id) REFERENCES courses(course_id),
    UNIQUE(student_id, course_id)
)
""")

# Insert 10 students
students = [
    ("Anna Reyes",), ("Carlos Dela Cruz",),
    ("Mika Santos",), ("John Garcia",),
    ("Sofia Cruz",), ("Mark Lopez",),
    ("Daniel Ramos",), ("Ella Flores",),
    ("Nathan Torres",), ("Grace Mendoza",)
]

cursor.executemany(
    "INSERT OR IGNORE INTO students (full_name) VALUES (?)",
    students
)

# Insert 5 courses
courses = [
    ("Electronics Engineering",),
    ("Electrical Engineering",),
    ("Computer Engineering",),
    ("Civil Engineering",),
    ("Mechanical Engineering",)
]

cursor.executemany(
    "INSERT OR IGNORE INTO courses (course_name) VALUES (?)",
    courses
)

# Insert at least 15 enrollments
enrollments = [
    (1, 1), (1, 3),
    (2, 2), (2, 4),
    (3, 1), (3, 5),
    (4, 3), (4, 4),
    (5, 2), (5, 5),
    (6, 1), (6, 3),
    (7, 2), (7, 4),
    (8, 5), (9, 1), (10, 3)
]

cursor.executemany("""
INSERT OR IGNORE INTO enrollments (student_id, course_id)
VALUES (?, ?)
""", enrollments)

conn.commit()


# Display all students and courses
def show_students():
    cursor.execute("SELECT * FROM students")
    print("\nSTUDENTS:")
    for row in cursor.fetchall():
        print(row)


def show_courses():
    cursor.execute("SELECT * FROM courses")
    print("\nCOURSES:")
    for row in cursor.fetchall():
        print(row)


# Register a new student
def add_student():
    name = input("Enter student name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    cursor.execute(
        "INSERT INTO students (full_name) VALUES (?)",
        (name,)
    )
    conn.commit()
    print("Student successfully registered!")


# Enroll student in a course
def enroll_student():
    show_students()
    show_courses()

    try:
        student_id = int(input("\nEnter student ID: "))
        course_id = int(input("Enter course ID: "))

        cursor.execute("""
        INSERT INTO enrollments (student_id, course_id)
        VALUES (?, ?)
        """, (student_id, course_id))

        conn.commit()
        print("Enrollment successful!")

    except sqlite3.IntegrityError:
        print("Warning: Duplicate enrollment or invalid ID.")

    except ValueError:
        print("Please enter valid numeric IDs.")


# List all courses of a student
def courses_by_student():
    try:
        student_id = int(input("Enter student ID: "))

        cursor.execute("""
        SELECT courses.course_name
        FROM enrollments
        JOIN courses
        ON enrollments.course_id = courses.course_id
        WHERE enrollments.student_id = ?
        """, (student_id,))

        results = cursor.fetchall()

        print("\nENROLLED COURSES:")
        if results:
            for course in results:
                print(course[0])
        else:
            print("No enrolled courses found.")

    except ValueError:
        print("Invalid student ID.")


# List all students in a course
def students_by_course():
    try:
        course_id = int(input("Enter course ID: "))

        cursor.execute("""
        SELECT students.full_name
        FROM enrollments
        JOIN students
        ON enrollments.student_id = students.student_id
        WHERE enrollments.course_id = ?
        """, (course_id,))

        results = cursor.fetchall()

        print("\nENROLLED STUDENTS:")
        if results:
            for student in results:
                print(student[0])
        else:
            print("No enrolled students found.")

    except ValueError:
        print("Invalid course ID.")


# Main menu
while True:
    print("\n===== COURSE ENROLLMENT TRACKER =====")
    print("1. Show Students")
    print("2. Show Courses")
    print("3. Register Student")
    print("4. Enroll Student")
    print("5. View Courses by Student")
    print("6. View Students by Course")
    print("7. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        show_students()
    elif choice == "2":
        show_courses()
    elif choice == "3":
        add_student()
    elif choice == "4":
        enroll_student()
    elif choice == "5":
        courses_by_student()
    elif choice == "6":
        students_by_course()
    elif choice == "7":
        break
    else:
        print("Invalid choice. Try again.")

conn.close()
