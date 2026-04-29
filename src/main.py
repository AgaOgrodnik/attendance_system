import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os

def run_script(script_name):
    script_path = os.path.join('src', script_name)
    subprocess.Popen([sys.executable, script_path])

def build_main_menu():
    window = tk.Tk()
    window.title("AI Attendance System")
    window.geometry("500x500")
    window.configure(bg='#f0f0f0')
    window.resizable(False, False)

    # Title
    tk.Label(
        window,
        text="AI-Powered Attendance System",
        font=('Arial', 18, 'bold'),
        bg='#f0f0f0'
    ).pack(pady=20)

    tk.Label(
        window,
        text="Facial Recognition with Predictive Analytics",
        font=('Arial', 11),
        bg='#f0f0f0',
        fg='#666666'
    ).pack()

    # Divider
    tk.Frame(window, bg='#cccccc', height=2).pack(fill='x', padx=40, pady=20)

    # Button style
    button_style = {
        'font': ('Arial', 12),
        'width': 30,
        'pady': 8,
        'cursor': 'hand2',
        'relief': 'flat',
        'bd': 0
    }

    # Train Model button
    tk.Button(
        window,
        text="🔧  Train Model",
        bg='#4a90d9',
        fg='white',
        command=lambda: run_script('train_model.py'),
        **button_style
    ).pack(pady=8)

    # Log Attendance button
    tk.Button(
        window,
        text="✓  Log Attendance",
        bg='#5cb85c',
        fg='white',
        command=lambda: run_script('log_attendance.py'),
        **button_style
    ).pack(pady=8)

    # View Dashboard button
    tk.Button(
        window,
        text="📊  View Dashboard",
        bg='#f0ad4e',
        fg='white',
        command=lambda: run_script('dashboard.py'),
        **button_style
    ).pack(pady=8)

    # Test Model button
    tk.Button(
        window,
        text="🧪  Test Model Accuracy",
        bg='#9b59b6',
        fg='white',
        command=lambda: run_script('test_model.py'),
        **button_style
    ).pack(pady=8)

    # Divider
    tk.Frame(window, bg='#cccccc', height=2).pack(fill='x', padx=40, pady=20)

    # Footer
    tk.Label(
        window,
        text="BSc Computer Science Final Year Project",
        font=('Arial', 9),
        bg='#f0f0f0',
        fg='#999999'
    ).pack()

    tk.Label(
        window,
        text="University of Leicester",
        font=('Arial', 9),
        bg='#f0f0f0',
        fg='#999999'
    ).pack()

    window.mainloop()

build_main_menu()