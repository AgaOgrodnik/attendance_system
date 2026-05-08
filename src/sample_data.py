import sqlite3
import random
from datetime import datetime, timedelta

print("Generating sample attendance data...")

db_path = 'database/attendance.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all modules from database
cursor.execute('SELECT id, module_name, total_sessions FROM modules')
modules = cursor.fetchall()

# Get all students
cursor.execute('SELECT id FROM students')
students = cursor.fetchall()

# Assign each student a random early and recent attendance rate
random.seed(42)
student_rates = {}
for student in students:
    student_id = student[0]
    early_rate = random.uniform(0.50, 1.0)
    # Recent rate can be higher or lower than early rate
    # Shift by up to 30% in either direction
    shift = random.uniform(-0.30, 0.10)
    recent_rate = max(0.1, min(1.0, early_rate + shift))
    student_rates[student_id] = (early_rate, recent_rate)

sessions_so_far = 10

for module_id, module_name, total_sessions in modules:
    print(f"Generating data for: {module_name}")

    for session_number in range(1, sessions_so_far + 1):
        session_name = f"{module_name} - Session {session_number}"

        from datetime import datetime, timedelta
        start_date = datetime.now() - timedelta(weeks=9)
        session_date = start_date + timedelta(weeks=session_number - 1)
        date = session_date.strftime('%Y-%m-%d')

        for student in students:
            student_id = student[0]
            early_rate, recent_rate = student_rates[student_id]

            # Use early rate for sessions 1-5, recent rate for sessions 6-10
            if session_number <= 5:
                rate = early_rate
            else:
                rate = recent_rate

            attends = random.random() < rate

            if attends:
                time = f"{random.randint(9, 11):02d}:{random.randint(0, 59):02d}:00"
                try:
                    cursor.execute('''
                        INSERT INTO attendance (student_id, module_id, session_name, date, time)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (student_id, module_id, session_name, date, time))
                except sqlite3.IntegrityError:
                    pass

conn.commit()
conn.close()

print("\nSample data generated successfully!")
print(f"Modules: {len(modules)}")
print(f"Sessions per module: {sessions_so_far} of 20")
print("Each student has a unique random attendance pattern")
print("Some students will naturally show a declining trend")
print("Done!")