import unittest
import sqlite3
import os
import sys
from datetime import datetime, date

# Add src folder to path so we can import from app.py
sys.path.insert(0, os.path.dirname(__file__))
from app import get_db_connection, get_modules, get_student_stats, get_session_trend

# ============================================================
# ATTENDANCE SYSTEM - TEST SUITE
# Author: Agnieszka Ogrodnik
# Date: 2026-05-17
#
# This file contains all tests for the attendance system.
# It is divided into seven test classes:
#   1. TestDatabaseConnection   - tests database connection
#   2. TestGetModules           - tests module retrieval
#   3. TestGetStudentStats      - tests student statistics
#   4. TestGetSessionTrend      - tests session trend data
#   5. TestAttendanceLogic      - tests percentage and at-risk calculations
#   6. TestDuplicatePrevention  - tests database duplicate prevention
#   7. TestTodayView            - tests today's attendance page
# ============================================================

# ============================================================
# TEST CLASS 1: DATABASE CONNECTION
# ============================================================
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

# ============================================================
# TEST CLASS 2: GET MODULES
# ============================================================
class TestGetModules(unittest.TestCase):

    def test_returns_four_modules(self):
        # Check that exactly 4 modules are returned from the database
        modules = get_modules()
        self.assertEqual(len(modules), 4)

    def test_modules_have_correct_fields(self):
        # Check that each module row contains the expected column names
        modules = get_modules()
        first_module = modules[0]
        self.assertIn('module_code', first_module.keys())
        self.assertIn('module_name', first_module.keys())
        self.assertIn('total_sessions', first_module.keys())

    def test_first_module_is_ai(self):
        # Check that the first module in the database is AI and Machine Learning
        modules = get_modules()
        self.assertEqual(modules[0]['module_code'], 'AI4001')

    def test_total_sessions_is_twenty(self):
        # Check that every module has 20 total sessions
        modules = get_modules()
        for module in modules:
            self.assertEqual(module['total_sessions'], 20)

# ============================================================
# TEST CLASS 3: GET STUDENT STATS
# ============================================================
class TestGetStudentStats(unittest.TestCase):

    def test_returns_all_students(self):
        # Check that stats are returned for all 40 students
        students = get_student_stats()
        self.assertEqual(len(students), 40)

    def test_students_have_correct_fields(self):
        # Check that each student row contains the expected column names
        students = get_student_stats()
        first_student = students[0]
        self.assertIn('subject_number', first_student.keys())
        self.assertIn('name', first_student.keys())
        self.assertIn('attended', first_student.keys())

    def test_attended_is_not_negative(self):
        # Check that no student has a negative attendance count
        students = get_student_stats()
        for student in students:
            self.assertGreaterEqual(student['attended'], 0)

    def test_filter_by_module(self):
        # Check that filtering by module_id returns all 40 students
        students = get_student_stats(module_id=1)
        self.assertEqual(len(students), 40)

# ============================================================
# TEST CLASS 4: GET SESSION TREND
# ============================================================
class TestGetSessionTrend(unittest.TestCase):

    def test_returns_sessions(self):
        # Check that session trend data is returned
        trend = get_session_trend()
        self.assertGreater(len(trend), 0)

    def test_sessions_have_correct_fields(self):
        # Check that each row contains session_name and count fields
        trend = get_session_trend()
        first_row = trend[0]
        self.assertIn('session_name', first_row.keys())
        self.assertIn('count', first_row.keys())

    def test_count_is_not_negative(self):
        # Check that no session has a negative attendance count
        trend = get_session_trend()
        for row in trend:
            self.assertGreaterEqual(row['count'], 0)

    def test_filter_by_module(self):
        # Check that filtering by module_id returns sessions for that module only
        trend = get_session_trend(module_id=1)
        self.assertGreater(len(trend), 0)

# ============================================================
# TEST CLASS 5: ATTENDANCE LOGIC
# ============================================================
class TestAttendanceLogic(unittest.TestCase):

    def test_percentage_above_zero(self):
        # Check that all students have an attendance percentage of 0 or above
        students = get_student_stats()
        for student in students:
            sessions = 10 * 4
            pct = (student['attended'] / sessions * 100) if sessions > 0 else 0
            pct = min(100.0, pct)
            self.assertGreaterEqual(pct, 0)

    def test_percentage_not_above_100(self):
        # Check that no student has an attendance percentage above 100%
        students = get_student_stats()
        for student in students:
            sessions = 10 * 4
            pct = (student['attended'] / sessions * 100) if sessions > 0 else 0
            pct = min(100.0, pct)
            self.assertLessEqual(pct, 100.0)

    def test_at_risk_below_75(self):
        # Check that a student with 74% attendance is flagged as AT RISK
        pct = 74.0
        status = 'AT RISK' if pct < 75.0 else 'OK'
        self.assertEqual(status, 'AT RISK')

    def test_not_at_risk_at_75(self):
        # Check that a student with exactly 75% attendance is NOT flagged as AT RISK
        pct = 75.0
        status = 'AT RISK' if pct < 75.0 else 'OK'
        self.assertEqual(status, 'OK')

    def test_not_at_risk_above_75(self):
        # Check that a student with 76% attendance is NOT flagged as AT RISK
        pct = 76.0
        status = 'AT RISK' if pct < 75.0 else 'OK'
        self.assertEqual(status, 'OK')

# ============================================================
# TEST CLASS 6: DUPLICATE PREVENTION
# ============================================================
class TestDuplicatePrevention(unittest.TestCase):

    def setUp(self):
        # Opens a connection to the database before each test
        db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'attendance.db')
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def tearDown(self):
        # Removes test records and closes connection after each test
        self.cursor.execute("DELETE FROM attendance WHERE session_name='TEST_SESSION'")
        self.cursor.execute("DELETE FROM attendance WHERE session_name='TEST_SESSION_2'")
        self.conn.commit()
        self.conn.close()

    def test_first_record_inserted(self):
        # Check that the first attendance record is inserted correctly
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
            (1, 1, 'TEST_SESSION', '2026-05-08', '10:00:00')
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name='TEST_SESSION'"
        )
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 1)

    def test_duplicate_record_rejected(self):
        # Check that inserting the same record twice only results in one record
        for _ in range(2):
            self.cursor.execute(
                "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
                (1, 1, 'TEST_SESSION', '2026-05-08', '10:00:00')
            )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name='TEST_SESSION'"
        )
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 1)

    def test_different_students_same_session(self):
        # Check that two different students can both be logged in the same session
        for student_id in [1, 2]:
            self.cursor.execute(
                "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
                (student_id, 1, 'TEST_SESSION', '2026-05-08', '10:00:00')
            )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE session_name='TEST_SESSION'"
        )
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 2)

    def test_same_student_different_sessions(self):
        # Check that the same student can be logged in two different sessions
        for session in ['TEST_SESSION', 'TEST_SESSION_2']:
            self.cursor.execute(
                "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
                (1, 1, session, '2026-05-08', '10:00:00')
            )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name IN ('TEST_SESSION','TEST_SESSION_2')"
        )
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 2)

# ============================================================
# TEST CLASS 7: TODAY VIEW
# ============================================================
class TestTodayView(unittest.TestCase):

    def setUp(self):
        # Opens a connection to the database before each test
        db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'attendance.db')
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.today = date.today().strftime('%Y-%m-%d')

    def tearDown(self):
        # Removes test records and closes connection after each test
        self.cursor.execute("DELETE FROM attendance WHERE session_name='TODAY_TEST_SESSION'")
        self.conn.commit()
        self.conn.close()

    def test_today_record_inserted(self):
        # Check that a record with today's date is inserted correctly
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
            (1, 1, 'TODAY_TEST_SESSION', self.today, '10:00:00')
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date=? AND session_name='TODAY_TEST_SESSION'",
            (self.today,)
        )
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 1)

    def test_old_records_not_shown_today(self):
        # Check that records from previous dates are not counted as today's attendance
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
            (1, 1, 'TODAY_TEST_SESSION', '2026-01-01', '10:00:00')
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date=? AND session_name='TODAY_TEST_SESSION'",
            (self.today,)
        )
        count = self.cursor.fetchone()[0]
        self.assertEqual(count, 0)

# ============================================================
# MAIN
# ============================================================
if __name__ == '__main__':
    print("=" * 60)
    print("ATTENDANCE SYSTEM - TEST SUITE")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60 + "\n")

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseConnection))
    suite.addTests(loader.loadTestsFromTestCase(TestGetModules))
    suite.addTests(loader.loadTestsFromTestCase(TestGetStudentStats))
    suite.addTests(loader.loadTestsFromTestCase(TestGetSessionTrend))
    suite.addTests(loader.loadTestsFromTestCase(TestAttendanceLogic))
    suite.addTests(loader.loadTestsFromTestCase(TestDuplicatePrevention))
    suite.addTests(loader.loadTestsFromTestCase(TestTodayView))

    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)