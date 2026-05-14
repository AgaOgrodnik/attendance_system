import sqlite3
import os

print("Setting up database...")

# Path to database file
db_path = 'database/attendance.db'

# Connect to database (creates the file if it doesn't exist)
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create students table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY,
        subject_number INTEGER UNIQUE,
        name TEXT NOT NULL
    )
''')

#create module table 
cursor.execute('''
    CREATE TABLE IF NOT EXISTS modules (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               module_code TEXT UNIQUE,
               module_name TEXT NOT NULL,
               total_sessions INTEGER NOT NULL
    )
''')

# Create attendance table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        module_id INTEGER,
        session_name TEXT,
        date TEXT,
        time TEXT,
        FOREIGN KEY (student_id) REFERENCES students(id)
        FOREIGN KEY (module_id) REFERENCES modules(id),
        UNIQUE(student_id, module_id, session_name)
    )
''')

# Add all 40 students (using subject numbers as names for now)
for i in range(1, 41):
    cursor.execute('''
        INSERT OR IGNORE INTO students (subject_number, name)
        VALUES (?, ?)
    ''', (i, f'Student {i}'))

# Add 4 modules
modules = [
    ('AI4001', 'AI and Machine Learning', 20),
    ('DS4002', 'Data Science and Big Data', 20),
    ('MW4003', 'Mobile and Web Development', 20),
    ('DB4004', 'Database Systems', 20),
]

for module_code, module_name, total_sessions in modules:
    cursor.execute('''
        INSERT OR IGNORE INTO modules (module_code, module_name, total_sessions)
        VALUES (?, ?, ?)
    ''', (module_code, module_name, total_sessions))

# Save and close
conn.commit()
conn.close()

print("Database created successfully!")
print("Tables created: students, modules, attendance")
print("40 students added")
print("4 modules added")
for module_code, module_name, total_sessions in modules:
    print(f" {module_code} - {module_name} - ({total_sessions} sessions)")