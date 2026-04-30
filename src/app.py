from flask import Flask, render_template  # Flask - web framework, render_template - loads HTML files
import sqlite3                             # SQLite3 - connects to our database

app = Flask(__name__)  # Creates the Flask application

# --- SETTINGS ---
db_path = 'database/attendance.db'  # Path to the database file
THRESHOLD = 75.0                    # Students below this attendance % are flagged as at risk
SESSIONS_SO_FAR = 10               # Number of sessions that have happened so far
TOTAL_SESSIONS = 20                # Total number of sessions in the module

def get_db_connection():
    # Opens a connection to the database
    conn = sqlite3.connect(db_path)
    # row_factory lets us access columns by name (e.g. row['name']) instead of index (e.g. row[0])
    conn.row_factory = sqlite3.Row
    return conn

def get_modules():
    # Returns all modules from the database
    conn = get_db_connection()
    modules = conn.execute('SELECT * FROM modules').fetchall()  # fetchall() returns every row
    conn.close()
    return modules

def get_student_stats(module_id=None):
    # Returns attendance stats for all students
    # If module_id is provided, filters by that module
    # If no module_id, returns overall stats across all modules
    conn = get_db_connection()
    if module_id:
        # Count how many sessions each student attended for this specific module
        students = conn.execute('''
            SELECT s.subject_number, s.name, COUNT(a.id) as attended
            FROM students s
            LEFT JOIN attendance a ON s.id = a.student_id AND a.module_id = ?
            GROUP BY s.id
            ORDER BY s.subject_number
        ''', (module_id,)).fetchall()
        # LEFT JOIN means students with zero attendance still appear in the results
    else:
        # Count how many sessions each student attended across all modules
        students = conn.execute('''
            SELECT s.subject_number, s.name, COUNT(a.id) as attended
            FROM students s
            LEFT JOIN attendance a ON s.id = a.student_id
            GROUP BY s.id
            ORDER BY s.subject_number
        ''').fetchall()
    conn.close()
    return students

def get_session_trend(module_id=None):
    # Returns how many students attended each session - used for the line chart
    # If module_id is provided, filters by that module
    conn = get_db_connection()
    if module_id:
        rows = conn.execute('''
            SELECT session_name, COUNT(DISTINCT student_id) as count
            FROM attendance
            WHERE module_id = ?
            GROUP BY session_name
            ORDER BY session_name
        ''', (module_id,)).fetchall()
        # COUNT(DISTINCT student_id) makes sure each student is only counted once per session
    else:
        rows = conn.execute('''
            SELECT session_name, COUNT(DISTINCT student_id) as count
            FROM attendance
            GROUP BY session_name
            ORDER BY session_name
        ''').fetchall()
    conn.close()
    return rows

@app.route('/')  # This tells Flask to run the index() function when someone visits the home page
def index():
    # Get all the data we need for the dashboard
    modules = get_modules()          # All modules
    students = get_student_stats()   # All student stats across all modules
    trend = get_session_trend()      # Session attendance trend for the line chart

    student_data = []  # Empty list - we will fill this with processed student data
    at_risk = 0        # Counter for how many students are at risk

    for s in students:
        # Calculate the total number of sessions across all modules
        sessions = SESSIONS_SO_FAR * len(modules)
        # Calculate attendance percentage
        pct = (s['attended'] / sessions * 100) if sessions > 0 else 0
        # Flag as at risk if below threshold
        status = 'AT RISK' if pct < THRESHOLD else 'OK'
        if status == 'AT RISK':
            at_risk += 1
        # Add this student's data to the list as a dictionary
        student_data.append({
            'id': s['subject_number'],
            'name': s['name'],
            'attended': s['attended'],
            'percentage': round(pct, 1),  # Round to 1 decimal place
            'status': status
        })

    # Extract session names and attendance counts for the charts
    trend_labels = [row['session_name'] for row in trend]  # e.g. ['Session 1', 'Session 2'...]
    trend_values = [row['count'] for row in trend]          # e.g. [38, 35, 40...]

    # Pass all the data to the HTML template to be displayed
    return render_template('dashboard.html',
        students=student_data,
        modules=modules,
        at_risk=at_risk,
        trend_labels=trend_labels,
        trend_values=trend_values,
        sessions_so_far=SESSIONS_SO_FAR,
        total_sessions=TOTAL_SESSIONS,
        threshold=THRESHOLD
    )

@app.route('/module/<int:module_id>')  # This runs when someone visits /module/1, /module/2 etc.
def module_view(module_id):
    # Same as index() but filtered by a specific module
    modules = get_modules()
    students = get_student_stats(module_id)   # Only this module's attendance
    trend = get_session_trend(module_id)       # Only this module's trend

    student_data = []
    at_risk = 0

    for s in students:
        # For a single module, divide by SESSIONS_SO_FAR (not multiplied by number of modules)
        pct = (s['attended'] / SESSIONS_SO_FAR * 100) if SESSIONS_SO_FAR > 0 else 0
        status = 'AT RISK' if pct < THRESHOLD else 'OK'
        if status == 'AT RISK':
            at_risk += 1
        student_data.append({
            'id': s['subject_number'],
            'name': s['name'],
            'attended': s['attended'],
            'percentage': round(pct, 1),
            'status': status
        })

    trend_labels = [row['session_name'] for row in trend]
    trend_values = [row['count'] for row in trend]

    # Find the current module details to display its name in the dashboard header
    current_module = next((m for m in modules if m['id'] == module_id), None)

    return render_template('dashboard.html',
        students=student_data,
        modules=modules,
        at_risk=at_risk,
        trend_labels=trend_labels,
        trend_values=trend_values,
        sessions_so_far=SESSIONS_SO_FAR,
        total_sessions=TOTAL_SESSIONS,
        threshold=THRESHOLD,
        current_module=current_module  # Passed so the header shows the module name
    )
@app.route('/student/<int:subject_number>')  # Runs when someone visits /student/1, /student/2 etc.
def student_profile(subject_number):
    conn = get_db_connection()
    
    # Get student details from database
    student = conn.execute(
        'SELECT * FROM students WHERE subject_number = ?', 
        (subject_number,)
    ).fetchone()
    
    if not student:
        return "Student not found", 404  # Return error if student does not exist
    
    # Get all attendance records for this student including module details
    attendance_records = conn.execute('''
        SELECT a.session_name, a.date, a.time, m.module_name, m.module_code
        FROM attendance a
        JOIN modules m ON a.module_id = m.id
        WHERE a.student_id = ?
        ORDER BY a.date, a.time
    ''', (student['id'],)).fetchall()
    
    # Get attendance stats broken down by module
    module_stats = conn.execute('''
        SELECT m.module_name, m.module_code, m.total_sessions,
               COUNT(a.id) as attended
        FROM modules m
        LEFT JOIN attendance a ON m.id = a.module_id AND a.student_id = ?
        GROUP BY m.id
    ''', (student['id'],)).fetchall()
    
    conn.close()
    modules = get_modules()
    
    # Calculate overall attendance percentage
    total_attended = len(attendance_records)
    total_possible = SESSIONS_SO_FAR * 4  # 4 modules
    overall_pct = round((total_attended / total_possible * 100), 1) if total_possible > 0 else 0
    status = 'AT RISK' if overall_pct < THRESHOLD else 'OK'
    
    return render_template('student.html',
        student=student,
        attendance_records=attendance_records,
        module_stats=module_stats,
        overall_pct=overall_pct,
        status=status,
        subject_number=subject_number,
        sessions_so_far=SESSIONS_SO_FAR,
        threshold=THRESHOLD,
        modules=modules
    )

if __name__ == '__main__':
    app.run(debug=True)  # debug=True means the server restarts automatically when you save changes