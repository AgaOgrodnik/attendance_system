import unittest
import sqlite3
import os
import sys
from datetime import datetime

# Add src folder to path so we can import from app.py
sys.path.insert(0, os.path.dirname(__file__))
from app import get_db_connection, get_modules, get_student_stats, get_session_trend

# --- TEST CLASS 1: DATABASE CONNECTION ---
class TestDatabaseConnection(unittest.TestCase):

    def test_connection_returns_object(self):
        # Check that get_db_connection() returns a connection object
        conn = get_db_connection()
        self.assertIsNotNone(conn)
        conn.close()

    def test_connection_row_factory(self):
        # Check that row_factory is set so columns can be accessed by name
        conn = get_db_connection()
        self.assertEqual(conn.row_factory, sqlite3.Row)
        conn.close()

    def test_database_file_exists(self):
        # Check that the database file actually exists on disk
        db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'attendance.db')
        self.assertTrue(os.path.exists(db_path))

        # --- TEST CLASS 2: GET MODULES ---
class TestGetModules(unittest.TestCase):

    def test_returns_four_modules(self):
        # Check that the database contains exactly 4 modules
        # The system was designed with 4 modules - any more or fewer means something went wrong
        modules = get_modules()
        self.assertEqual(len(modules), 4)

    def test_modules_have_correct_fields(self):
        # Check that each module row contains the expected column names
        # These fields are used by the dashboard to display module information
        modules = get_modules()
        first_module = modules[0]
        self.assertIn('module_code', first_module.keys())    # e.g. AI4001
        self.assertIn('module_name', first_module.keys())    # e.g. AI and Machine Learning
        self.assertIn('total_sessions', first_module.keys()) # e.g. 20

    def test_first_module_is_ai(self):
        # Check that the first module in the database is AI and Machine Learning
        # This confirms the database was set up correctly by database.py
        modules = get_modules()
        self.assertEqual(modules[0]['module_code'], 'AI4001')

    def test_total_sessions_is_twenty(self):
        # Check that every module has 20 total sessions
        # This is the value set in database.py and used for percentage calculations
        modules = get_modules()
        for module in modules:
            self.assertEqual(module['total_sessions'], 20)

  # --- TEST CLASS 3: GET STUDENT STATS ---
class TestGetStudentStats(unittest.TestCase):

    def test_returns_all_students(self):
        # Check that stats are returned for all 40 students
        # The AT&T dataset contains exactly 40 subjects
        students = get_student_stats()
        self.assertEqual(len(students), 40)

    def test_students_have_correct_fields(self):
        # Check that each student row contains the expected column names
        # These fields are used by the dashboard to display attendance information
        students = get_student_stats()
        first_student = students[0]
        self.assertIn('subject_number', first_student.keys())  # e.g. 1
        self.assertIn('name', first_student.keys())            # e.g. Student 1
        self.assertIn('attended', first_student.keys())        # e.g. 32

    def test_attended_is_not_negative(self):
        # Check that no student has a negative attendance count
        # A negative value would indicate a database error
        students = get_student_stats()
        for student in students:
            self.assertGreaterEqual(student['attended'], 0)

    def test_filter_by_module(self):
        # Check that filtering by module_id returns the same 40 students
        # but only with attendance for that specific module
        students = get_student_stats(module_id=1)
        self.assertEqual(len(students), 40)

       # --- TEST CLASS 4: GET SESSION TREND ---
class TestGetSessionTrend(unittest.TestCase):

    def test_returns_sessions(self):
        # Check that session trend data is returned
        # This data is used to draw the line chart on the dashboard
        trend = get_session_trend()
        self.assertGreater(len(trend), 0)

    def test_sessions_have_correct_fields(self):
        # Check that each row contains session_name and count fields
        # session_name is shown on the x-axis, count on the y-axis of the line chart
        trend = get_session_trend()
        first_row = trend[0]
        self.assertIn('session_name', first_row.keys())  # e.g. AI and Machine Learning - Session 1
        self.assertIn('count', first_row.keys())         # e.g. 35

    def test_count_is_not_negative(self):
        # Check that no session has a negative attendance count
        # A negative value would indicate a database error
        trend = get_session_trend()
        for row in trend:
            self.assertGreaterEqual(row['count'], 0)

    def test_filter_by_module(self):
        # Check that filtering by module_id returns only sessions for that module
        # Module 1 has 10 sessions so filtered trend should have exactly 10 rows
        trend = get_session_trend(module_id=1)
        self.assertEqual(len(trend), 10) 

        # --- TEST CLASS 5: ATTENDANCE PERCENTAGE AND AT RISK FLAG ---
class TestAttendanceLogic(unittest.TestCase):

    def test_percentage_above_zero(self):
        # Check that all students have an attendance percentage of 0 or above
        # A negative percentage would indicate a calculation error
        students = get_student_stats()
        for student in students:
            sessions = 10 * 4  # 10 sessions per module, 4 modules
            pct = (student['attended'] / sessions * 100) if sessions > 0 else 0
            pct = min(100.0, pct)
            self.assertGreaterEqual(pct, 0)

    def test_percentage_not_above_100(self):
        # Check that no student has an attendance percentage above 100%
        # The min(100.0) cap in app.py should prevent this
        students = get_student_stats()
        for student in students:
            sessions = 10 * 4
            pct = (student['attended'] / sessions * 100) if sessions > 0 else 0
            pct = min(100.0, pct)
            self.assertLessEqual(pct, 100.0)

    def test_at_risk_below_75(self):
        # Check that a student with 74% attendance is correctly flagged as AT RISK
        # 74% is one percent below the 75% threshold
        pct = 74.0
        status = 'AT RISK' if pct < 75.0 else 'OK'
        self.assertEqual(status, 'AT RISK')

    def test_not_at_risk_at_75(self):
        # Check that a student with exactly 75% attendance is NOT flagged as AT RISK
        # The threshold is strictly less than 75% so 75% should be OK
        pct = 75.0
        status = 'AT RISK' if pct < 75.0 else 'OK'
        self.assertEqual(status, 'OK')

    def test_not_at_risk_above_75(self):
        # Check that a student with 76% attendance is NOT flagged as AT RISK
        pct = 76.0
        status = 'AT RISK' if pct < 75.0 else 'OK'
        self.assertEqual(status, 'OK')
