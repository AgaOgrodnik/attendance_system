import tkinter as tk
from tkinter import ttk
import sqlite3

db_path = 'database/attendance.db'
THRESHOLD = 75.0
TOTAL_SESSIONS = 20
SESSIONS_SO_FAR = 10

def get_modules():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, module_code, module_name, total_sessions FROM modules')
    modules = cursor.fetchall()
    conn.close()
    return modules

def get_student_attendance(module_id=None):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    if module_id:
        # Early sessions 1-5
        cursor.execute('''
            SELECT s.subject_number, s.name,
                COUNT(CASE WHEN CAST(SUBSTR(a.session_name, -1) AS INTEGER) <= 5 
                      OR CAST(SUBSTR(a.session_name, -2) AS INTEGER) <= 5
                      THEN 1 END) as early_attended,
                COUNT(CASE WHEN CAST(SUBSTR(a.session_name, -2) AS INTEGER) >= 6
                      THEN 1 END) as recent_attended,
                COUNT(a.id) as total_attended
            FROM students s
            LEFT JOIN attendance a ON s.id = a.student_id AND a.module_id = ?
            GROUP BY s.id
            ORDER BY s.subject_number
        ''', (module_id,))
    else:
        cursor.execute('''
            SELECT s.subject_number, s.name,
                COUNT(CASE WHEN CAST(SUBSTR(a.session_name, -1) AS INTEGER) <= 5
                      OR CAST(SUBSTR(a.session_name, -2) AS INTEGER) <= 5
                      THEN 1 END) as early_attended,
                COUNT(CASE WHEN CAST(SUBSTR(a.session_name, -2) AS INTEGER) >= 6
                      THEN 1 END) as recent_attended,
                COUNT(a.id) as total_attended
            FROM students s
            LEFT JOIN attendance a ON s.id = a.student_id
            GROUP BY s.id
            ORDER BY s.subject_number
        ''')

    students = cursor.fetchall()
    conn.close()
    return students

def predict_final_attendance(early_attended, recent_attended, total_sessions):
    if recent_attended == 0:
        recent_rate = 0
    else:
        recent_rate = recent_attended / 5
    # Use recent rate to predict remaining 10 sessions
    predicted_remaining = recent_rate * 10
    total_predicted = early_attended + recent_attended + predicted_remaining
    return (total_predicted / total_sessions) * 100

def build_table(parent, students, sessions_so_far, total_sessions):
    # Scrollbar
    scrollbar = ttk.Scrollbar(parent)
    scrollbar.pack(side='right', fill='y')

    # Table columns
    columns = ('ID', 'Name', 'Attended', 'Current %', 'Predicted %', 'Status')
    tree = ttk.Treeview(parent, columns=columns, show='headings', yscrollcommand=scrollbar.set)
    scrollbar.config(command=tree.yview)

    # Column widths
    tree.column('ID', width=50, anchor='center')
    tree.column('Name', width=120, anchor='center')
    tree.column('Attended', width=100, anchor='center')
    tree.column('Current %', width=90, anchor='center')
    tree.column('Predicted %', width=100, anchor='center')
    tree.column('Status', width=100, anchor='center')

    for col in columns:
        tree.heading(col, text=col)

    # Tags
    tree.tag_configure('at_risk', foreground='#d9534f')
    tree.tag_configure('ok', foreground='#5cb85c')
    tree.tag_configure('predicted_risk', foreground='#f0ad4e')

    at_risk_count = 0
    predicted_risk_count = 0

    for subject_number, name, early_attended, recent_attended, total_attended in students:
        current_pct = (total_attended / sessions_so_far * 100) if sessions_so_far > 0 else 0
        predicted_pct = predict_final_attendance(early_attended, recent_attended, total_sessions)

        currently_at_risk = current_pct < THRESHOLD
        predicted_at_risk = predicted_pct < THRESHOLD

        if currently_at_risk:
            status = 'AT RISK'
            tag = 'at_risk'
            at_risk_count += 1
        elif predicted_at_risk:
            status = 'PREDICTED RISK'
            tag = 'predicted_risk'
            predicted_risk_count += 1
        else:
            status = 'OK'
            tag = 'ok'

        tree.insert('', 'end', values=(
            subject_number,
            name,
            f"{total_attended} / {sessions_so_far}",
            f"{current_pct:.1f}%",
            f"{predicted_pct:.1f}%",
            status
        ), tags=(tag,))

    tree.pack(fill='both', expand=True)
    return at_risk_count, predicted_risk_count

def build_dashboard():
    modules = get_modules()

    window = tk.Tk()
    window.title("AI Attendance System - Dashboard")
    window.geometry("750x600")
    window.configure(bg='#f0f0f0')

    # Title
    tk.Label(
        window,
        text="Student Attendance Dashboard",
        font=('Arial', 18, 'bold'),
        bg='#f0f0f0'
    ).pack(pady=10)

    # Legend
    legend_frame = tk.Frame(window, bg='#f0f0f0')
    legend_frame.pack(pady=3)

    tk.Label(legend_frame, text="■", fg='#d9534f', bg='#f0f0f0', font=('Arial', 12)).pack(side='left')
    tk.Label(legend_frame, text=" At Risk  ", bg='#f0f0f0', font=('Arial', 10)).pack(side='left')
    tk.Label(legend_frame, text="■", fg='#f0ad4e', bg='#f0f0f0', font=('Arial', 12)).pack(side='left')
    tk.Label(legend_frame, text=" Predicted Risk  ", bg='#f0f0f0', font=('Arial', 10)).pack(side='left')
    tk.Label(legend_frame, text="■", fg='#5cb85c', bg='#f0f0f0', font=('Arial', 12)).pack(side='left')
    tk.Label(legend_frame, text=" OK", bg='#f0f0f0', font=('Arial', 10)).pack(side='left')

    # Tabs
    notebook = ttk.Notebook(window)
    notebook.pack(fill='both', expand=True, padx=20, pady=10)

    # Overall tab
    overall_frame = tk.Frame(notebook, bg='#f0f0f0')
    notebook.add(overall_frame, text='Overall')

    overall_students = get_student_attendance()

    # Summary bar for overall
    summary_frame = tk.Frame(overall_frame, bg='#4a90d9', padx=10, pady=8)
    summary_frame.pack(fill='x')
    tk.Label(
        summary_frame,
        text=f"All Modules   |   Sessions: {SESSIONS_SO_FAR} of {TOTAL_SESSIONS}   |   Threshold: {THRESHOLD}%",
        font=('Arial', 10),
        bg='#4a90d9',
        fg='white'
    ).pack()

    at_risk, predicted_risk = build_table(overall_frame, overall_students, SESSIONS_SO_FAR * len(modules), TOTAL_SESSIONS * len(modules))

    # Bottom summary
    tk.Label(
        overall_frame,
        text=f"⚠ {at_risk} students currently at risk   |   ⚠ {predicted_risk} students predicted to fall below threshold",
        font=('Arial', 10, 'bold'),
        bg='#f0f0f0',
        fg='#d9534f'
    ).pack(pady=8)

    # Module tabs
    for module_id, module_code, module_name, total_sessions in modules:
        module_frame = tk.Frame(notebook, bg='#f0f0f0')
        notebook.add(module_frame, text=module_code)

        module_students = get_student_attendance(module_id)

        # Summary bar
        summary_frame = tk.Frame(module_frame, bg='#4a90d9', padx=10, pady=8)
        summary_frame.pack(fill='x')
        tk.Label(
            summary_frame,
            text=f"{module_name}   |   Sessions: {SESSIONS_SO_FAR} of {total_sessions}   |   Threshold: {THRESHOLD}%",
            font=('Arial', 10),
            bg='#4a90d9',
            fg='white'
        ).pack()

        at_risk, predicted_risk = build_table(module_frame, module_students, SESSIONS_SO_FAR, total_sessions)

        tk.Label(
            module_frame,
            text=f"⚠ {at_risk} students currently at risk   |   ⚠ {predicted_risk} students predicted to fall below threshold",
            font=('Arial', 10, 'bold'),
            bg='#f0f0f0',
            fg='#d9534f'
        ).pack(pady=8)

    window.mainloop()

build_dashboard()