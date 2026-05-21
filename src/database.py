# This script creates the SQLite database and defines the three tables used by the system.

import sqlite3  # Built-in Python library for working with SQLite databases
import os       # OS library for file path operations

print("Setting up database...")

# Path to the database file
# SQLite stores the entire database in a single file
db_path = 'database/attendance.db'

# Connect to the database
# If the file does not exist, SQLite creates it automatically
conn = sqlite3.connect(db_path)

# Create a cursor object to execute SQL commands
cursor = conn.cursor()

# Create the students table
# subject_number is the AT&T dataset subject ID (1-40)
# UNIQUE ensures no two students can have the same subject number
cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY,
        subject_number INTEGER UNIQUE,
        name TEXT NOT NULL
    )
''')

# Create the modules table
# Stores the four modules used in the system
# UNIQUE on module_code prevents duplicate modules being inserted
cursor.execute('''
    CREATE TABLE IF NOT EXISTS modules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        module_code TEXT UNIQUE,
        module_name TEXT NOT NULL,
        total_sessions INTEGER NOT NULL
    )
''')

# Create the attendance table
# Records each attendance event with student, module, session, date and time
# FOREIGN KEY constraints link attendance records to valid students and modules
# UNIQUE constraint on (student_id, module_id, session_name) prevents duplicate entries
# for the same student in the same session
cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        module_id INTEGER,
        session_name TEXT,
        date TEXT,
        time TEXT,
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (module_id) REFERENCES modules(id),
        UNIQUE(student_id, module_id, session_name)
    )
''')

# Insert all 40 students into the students table
# INSERT OR IGNORE skips the insert if the student already exists
for i in range(1, 41):
    cursor.execute('''
        INSERT OR IGNORE INTO students (subject_number, name)
        VALUES (?, ?)
    ''', (i, f'Student {i}'))

# Define the four modules used in the system
# Each module has a code, a name, and a total number of sessions
modules = [
    ('AI4001', 'AI and Machine Learning', 20),
    ('DS4002', 'Data Science and Big Data', 20),
    ('MW4003', 'Mobile and Web Development', 20),
    ('DB4004', 'Database Systems', 20),
]

# Insert each module into the modules table
# INSERT OR IGNORE skips the insert if the module already exists
for module_code, module_name, total_sessions in modules:
    cursor.execute('''
        INSERT OR IGNORE INTO modules (module_code, module_name, total_sessions)
        VALUES (?, ?, ?)
    ''', (module_code, module_name, total_sessions))

# Save all changes to the database file
conn.commit()

# Close the database connection
conn.close()

print("Database created successfully!")
print("Tables created: students, modules, attendance")
print("40 students added")
print("4 modules added")
for module_code, module_name, total_sessions in modules:
    print(f" {module_code} - {module_name} - ({total_sessions} sessions)")