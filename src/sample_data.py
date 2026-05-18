import sqlite3                        # SQLite3 - lets us connect to and write to the database
import random                         # Random - used to generate random attendance patterns
from datetime import datetime, timedelta  # DateTime - used to calculate session dates

print("Generating sample attendance data...")

db_path = 'database/attendance.db'   # Path to our SQLite database file

conn = sqlite3.connect(db_path)       # Open a connection to the database file
cursor = conn.cursor()                # Create a cursor to run SQL commands

# --- FETCH DATA FROM DATABASE ---
# Get all modules including their names and total session counts
cursor.execute('SELECT id, module_name, total_sessions FROM modules')
modules = cursor.fetchall()

# Get all student IDs from the database
cursor.execute('SELECT id FROM students')
students = cursor.fetchall()

# --- ASSIGN RANDOM ATTENDANCE RATES ---
# Each student gets a unique early rate and recent rate
# This creates realistic variation - some students improve, some decline
random.seed(42)   # Fixed seed ensures the same data is generated every time this script runs

student_rates = {}
for student in students:
    student_id = student[0]
    early_rate = random.uniform(0.50, 1.0)    # Attendance rate for sessions 1-5 (50% to 100%)
    
    # Recent rate shifts by up to 30% down or 10% up compared to early rate
    # This simulates students whose attendance changes over the semester
    shift = random.uniform(-0.30, 0.10)
    recent_rate = max(0.1, min(1.0, early_rate + shift))  # Clamped between 10% and 100%
    
    student_rates[student_id] = (early_rate, recent_rate)

# --- GENERATE ATTENDANCE RECORDS ---
sessions_so_far = 10   # Number of sessions to simulate per module

for module_id, module_name, total_sessions in modules:
    print(f"Generating data for: {module_name}")
    
    for session_number in range(1, sessions_so_far + 1):
        session_name = f"{module_name} - Session {session_number}"
        
        # Calculate the date for this session
        # Session 1 starts 9 weeks ago, each subsequent session is one week later
        start_date = datetime.now() - timedelta(weeks=9)
        session_date = start_date + timedelta(weeks=session_number - 1)
        date = session_date.strftime('%Y-%m-%d')   # Format: 2026-04-29
        
        for student in students:
            student_id = student[0]
            early_rate, recent_rate = student_rates[student_id]
            
            # Use early rate for sessions 1-5, recent rate for sessions 6-10
            # This creates a trend - attendance can improve or decline mid-semester
            if session_number <= 5:
                rate = early_rate
            else:
                rate = recent_rate
            
            # Randomly decide if this student attended based on their rate
            attends = random.random() < rate
            
            if attends:
                # Generate a random time between 9am and 11am for the attendance record
                time = f"{random.randint(9, 11):02d}:{random.randint(0, 59):02d}:00"
                
                try:
                    # Insert attendance record into the database
                    cursor.execute('''
                        INSERT INTO attendance (student_id, module_id, session_name, date, time)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (student_id, module_id, session_name, date, time))
                    # The UNIQUE constraint on (student_id, module_id, session_name)
                    # prevents duplicate records for the same student in the same session
                    
                except sqlite3.IntegrityError:
                    # If a duplicate record is detected, silently skip it
                    pass

# --- CLEANUP ---
conn.commit()    # Save all changes to the database
conn.close()     # Close the database connection

print("\nSample data generated successfully!")
print(f"Modules: {len(modules)}")
print(f"Sessions per module: {sessions_so_far} of 20")
print("Each student has a unique random attendance pattern")
print("Some students will naturally show a declining trend")
print("Done!")