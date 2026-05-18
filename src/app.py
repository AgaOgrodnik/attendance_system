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
    conn = sqlite3.connect(db_path)         # Connect to the SQLite database file
    conn.row_factory = sqlite3.Row          # Allows columns to be accessed by name instead of index
    return conn                             # Return the connection so it can be used elsewhere

def get_modules():
    # Returns all modules from the database
    conn = get_db_connection()                                      # Open database connection
    modules = conn.execute('SELECT * FROM modules').fetchall()      # Fetch every module row
    conn.close()                                                     # Close the connection
    return modules                                                   # Return the list of modules

def get_student_stats(module_id=None):
    # Returns attendance stats for all students
    # If module_id is provided, filters by that module
    # If no module_id, returns overall stats across all modules
    conn = get_db_connection()          # Open database connection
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
    conn.close()        # Close the connection
    return students     # Return the list of students with their attendance counts

def get_session_trend(module_id=None):
    # Returns how many students attended each session - used for the line chart
    # If module_id is provided, filters by that module
    conn = get_db_connection()      # Open database connection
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
    conn.close()    # Close the connection
    return rows     # Return the list of sessions with attendance counts

@app.route('/')  # This tells Flask to run the index() function when someone visits the home page
def index():
    modules = get_modules()          # Get all modules from the database
    students = get_student_stats()   # Get all student stats across all modules
    trend = get_session_trend()      # Get session attendance trend for the line chart

    student_data = []   # Empty list to be filled with processed student data
    at_risk = 0         # Counter for how many students are at risk

    for s in students:
        sessions = SESSIONS_SO_FAR * len(modules)                       # Total sessions across all modules
        pct = (s['attended'] / sessions * 100) if sessions > 0 else 0  # Calculate attendance percentage
        pct = min(100.0, pct)                                           # Cap at 100% to avoid inflated values
        status = 'AT RISK' if pct < THRESHOLD else 'OK'                # Flag as at risk if below threshold
        if status == 'AT RISK':
            at_risk += 1                                                # Increment at risk counter
        student_data.append({
            'id': s['subject_number'],          # Student subject number
            'name': s['name'],                  # Student name
            'attended': s['attended'],          # Number of sessions attended
            'percentage': round(pct, 1),        # Attendance percentage rounded to 1 decimal place
            'status': status                    # AT RISK or OK
        })

    trend_labels = [row['session_name'] for row in trend]  # Session names for the chart x-axis
    trend_values = [row['count'] for row in trend]          # Attendance counts for the chart y-axis

    return render_template('dashboard.html',        # Load the dashboard HTML template
        students=student_data,                      # Pass student data to the template
        modules=modules,                            # Pass modules list to the template
        at_risk=at_risk,                            # Pass at risk count to the template
        trend_labels=trend_labels,                  # Pass session names to the template
        trend_values=trend_values,                  # Pass attendance counts to the template
        sessions_so_far=SESSIONS_SO_FAR,            # Pass sessions so far to the template
        total_sessions=TOTAL_SESSIONS,              # Pass total sessions to the template
        threshold=THRESHOLD                         # Pass threshold to the template
    )

@app.route('/module/<int:module_id>')  # Runs when someone visits /module/1, /module/2 etc.
def module_view(module_id):
    modules = get_modules()                     # Get all modules from the database
    students = get_student_stats(module_id)     # Get attendance stats for this module only
    trend = get_session_trend(module_id)        # Get session trend for this module only

    student_data = []   # Empty list to be filled with processed student data
    at_risk = 0         # Counter for how many students are at risk

    for s in students:
        pct = (s['attended'] / SESSIONS_SO_FAR * 100) if SESSIONS_SO_FAR > 0 else 0  # Calculate attendance percentage for this module
        pct = min(100.0, pct)                                                          # Cap at 100% to avoid inflated values
        status = 'AT RISK' if pct < THRESHOLD else 'OK'                               # Flag as at risk if below threshold
        if status == 'AT RISK':
            at_risk += 1                                                               # Increment at risk counter
        student_data.append({
            'id': s['subject_number'],          # Student subject number
            'name': s['name'],                  # Student name
            'attended': s['attended'],          # Number of sessions attended
            'percentage': round(pct, 1),        # Attendance percentage rounded to 1 decimal place
            'status': status                    # AT RISK or OK
        })

    trend_labels = [row['session_name'] for row in trend]  # Session names for the chart x-axis
    trend_values = [row['count'] for row in trend]          # Attendance counts for the chart y-axis

    current_module = next((m for m in modules if m['id'] == module_id), None)  # Find current module details

    return render_template('dashboard.html',        # Load the dashboard HTML template
        students=student_data,                      # Pass student data to the template
        modules=modules,                            # Pass modules list to the template
        at_risk=at_risk,                            # Pass at risk count to the template
        trend_labels=trend_labels,                  # Pass session names to the template
        trend_values=trend_values,                  # Pass attendance counts to the template
        sessions_so_far=SESSIONS_SO_FAR,            # Pass sessions so far to the template
        total_sessions=TOTAL_SESSIONS,              # Pass total sessions to the template
        threshold=THRESHOLD,                        # Pass threshold to the template
        current_module=current_module               # Pass current module details to the template
    )

@app.route('/student/<int:subject_number>')  # Runs when someone visits /student/1, /student/2 etc.
def student_profile(subject_number):
    conn = get_db_connection()      # Open database connection

    student = conn.execute(
        'SELECT * FROM students WHERE subject_number = ?',
        (subject_number,)
    ).fetchone()                    # Fetch the student record matching this subject number

    if not student:
        return "Student not found", 404     # Return error if student does not exist

    attendance_records = conn.execute('''
        SELECT a.session_name, a.date, a.time, m.module_name, m.module_code
        FROM attendance a
        JOIN modules m ON a.module_id = m.id
        WHERE a.student_id = ?
        ORDER BY a.date, a.time
    ''', (student['id'],)).fetchall()       # Fetch all attendance records for this student

    module_stats = conn.execute('''
        SELECT m.module_name, m.module_code, m.total_sessions,
               COUNT(a.id) as attended
        FROM modules m
        LEFT JOIN attendance a ON m.id = a.module_id AND a.student_id = ?
        GROUP BY m.id
    ''', (student['id'],)).fetchall()       # Fetch attendance stats broken down by module

    conn.close()                # Close the database connection
    modules = get_modules()     # Get all modules for the navigation menu

    total_attended = len(attendance_records)                # Count total sessions this student attended
    total_possible = SESSIONS_SO_FAR * 4                   # Total possible sessions across all 4 modules
    overall_pct = min(100.0, round((total_attended / total_possible * 100), 1)) if total_possible > 0 else 0
    # Cap at 100% to prevent inflated values caused by additional sessions logged via log_attendance.py
    status = 'AT RISK' if overall_pct < THRESHOLD else 'OK'    # Flag as at risk if below threshold

    return render_template('student.html',              # Load the student profile HTML template
        student=student,                                # Pass student details to the template
        attendance_records=attendance_records,          # Pass attendance records to the template
        module_stats=module_stats,                      # Pass module stats to the template
        overall_pct=overall_pct,                        # Pass overall attendance percentage to the template
        status=status,                                  # Pass at risk status to the template
        subject_number=subject_number,                  # Pass subject number to the template
        sessions_so_far=SESSIONS_SO_FAR,                # Pass sessions so far to the template
        threshold=THRESHOLD,                            # Pass threshold to the template
        modules=modules                                 # Pass modules list to the template
    )

@app.route('/today')  # Runs when someone visits /today
def today_view():
    conn = get_db_connection()      # Open database connection
    modules = get_modules()         # Get all modules for navigation menu

    # Get today's date in the same format used when logging attendance
    from datetime import date
    today = date.today().strftime('%Y-%m-%d')

    # Fetch all students who attended today with their session and module details
    records = conn.execute('''
        SELECT s.subject_number, s.name, a.session_name, a.time, m.module_name
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        JOIN modules m ON a.module_id = m.id
        WHERE a.date = ?
        ORDER BY a.time
    ''', (today,)).fetchall()
    conn.close()    # Close the database connection

    return render_template('today.html',    # Load the today HTML template
        records=records,                    # Pass today's attendance records
        modules=modules,                    # Pass modules for navigation
        today=today                         # Pass today's date to display
    )

if __name__ == '__main__':
    app.run(debug=True)     # debug=True means the server restarts automatically when you save changes