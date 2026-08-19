
import sqlite3


conn = sqlite3.connect("college.db")

cursor = conn.cursor()


cursor.execute("""
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT,
    department TEXT,
    marks INTEGER
)
""")


students = [
    (1, "Rahul", "Computer Science", 85),
    (2, "Priya", "Electronics", 92),
    (3, "Arun", "Mechanical", 76),
    (4, "Sneha", "Computer Science", 95)
]


cursor.executemany(
    "INSERT INTO students VALUES (?, ?, ?, ?)",
    students
)


conn.commit()
conn.close()


print("college.db created successfully!")

