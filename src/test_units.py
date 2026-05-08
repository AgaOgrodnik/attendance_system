import unittest
import sqlite3
import os
import sys
import logging
from datetime import datetime

# Setup logging to file
logging.basicConfig(
    filename='test_log.txt',
    level=logging.INFO,
    format='%(message)s',
    filemode='w'
)

def log_result(test_name, passed, expected, got):
    status = "PASS" if passed else "FAIL"
    message = f"[{status}] {test_name} - expected: {expected}, got: {got}"
    logging.info(message)
    print(message)


class TestFaceRecognition(unittest.TestCase):
    """Tests for the face recognition model"""

    def setUp(self):
        import cv2
        self.recogniser = cv2.face.LBPHFaceRecognizer_create()
        model_path = os.path.join(os.path.dirname(__file__), '..', 'training', 'trained_model.yml')
        self.recogniser.read(model_path)
        self.dataset_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'att_faces')

    def test_known_face_returns_correct_student(self):
        """Given a known face image, the model should return the correct student ID"""
        import cv2
        import numpy as np
        image_path = os.path.join(self.dataset_path, 's1', '9.pgm')
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        label, confidence = self.recogniser.predict(image)
        expected = 1
        passed = label == expected
        log_result('test_known_face_returns_correct_student', passed, expected, label)
        self.assertEqual(label, expected)

    def test_different_image_same_student(self):
        """Given a different image of the same student, model should still return correct ID"""
        import cv2
        image_path = os.path.join(self.dataset_path, 's1', '10.pgm')
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        label, confidence = self.recogniser.predict(image)
        expected = 1
        passed = label == expected
        log_result('test_different_image_same_student', passed, expected, label)
        self.assertEqual(label, expected)

    def test_confidence_within_acceptable_range(self):
        """Given a known face, confidence score should be below 100 (good match)"""
        import cv2
        image_path = os.path.join(self.dataset_path, 's1', '9.pgm')
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        label, confidence = self.recogniser.predict(image)
        expected = 'below 100'
        got = f'{confidence:.2f}'
        passed = confidence < 100
        log_result('test_confidence_within_acceptable_range', passed, expected, got)
        self.assertLess(confidence, 100)

    def test_second_student_correctly_identified(self):
        """Given a face from subject 2, model should return student ID 2"""
        import cv2
        image_path = os.path.join(self.dataset_path, 's2', '9.pgm')
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        label, confidence = self.recogniser.predict(image)
        expected = 2
        passed = label == expected
        log_result('test_second_student_correctly_identified', passed, expected, label)
        self.assertEqual(label, expected)


class TestAttendanceLogging(unittest.TestCase):
    """Tests for attendance logging functionality"""

    def setUp(self):
        self.db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'attendance.db')
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

    def tearDown(self):
        self.conn.close()

    def test_attendance_record_logged_correctly(self):
        """Given a student ID and session, attendance record should appear in database"""
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module, session_name, date, time) VALUES (?, ?, ?, ?, ?)",
            (1, 'Test Module', 'Test Session', '2026-05-08', '10:00:00')
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name='Test Session'"
        )
        count = self.cursor.fetchone()[0]
        expected = 'at least 1 record'
        got = f'{count} record(s)'
        passed = count >= 1
        log_result('test_attendance_record_logged_correctly', passed, expected, got)
        self.assertGreaterEqual(count, 1)
        # Clean up
        self.cursor.execute("DELETE FROM attendance WHERE session_name='Test Session'")
        self.conn.commit()

    def test_duplicate_attendance_prevented(self):
        """Given the same student and session, duplicate record should not be inserted"""
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module, session_name, date, time) VALUES (?, ?, ?, ?, ?)",
            (1, 'Test Module', 'Duplicate Session', '2026-05-08', '10:00:00')
        )
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module, session_name, date, time) VALUES (?, ?, ?, ?, ?)",
            (1, 'Test Module', 'Duplicate Session', '2026-05-08', '10:00:00')
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name='Duplicate Session'"
        )
        count = self.cursor.fetchone()[0]
        expected = 1
        passed = count == expected
        log_result('test_duplicate_attendance_prevented', passed, expected, count)
        self.assertEqual(count, 1)
        # Clean up
        self.cursor.execute("DELETE FROM attendance WHERE session_name='Duplicate Session'")
        self.conn.commit()

    def test_attendance_date_recorded_correctly(self):
        """Given a logged attendance, the date should match today's date"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module, session_name, date, time) VALUES (?, ?, ?, ?, ?)",
            (2, 'Test Module', 'Date Test Session', today, '11:00:00')
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT date FROM attendance WHERE student_id=2 AND session_name='Date Test Session'"
        )
        result = self.cursor.fetchone()
        expected = today
        got = result[0] if result else 'no record found'
        passed = got == expected
        log_result('test_attendance_date_recorded_correctly', passed, expected, got)
        self.assertEqual(got, expected)
        # Clean up
        self.cursor.execute("DELETE FROM attendance WHERE session_name='Date Test Session'")
        self.conn.commit()


class TestAttendanceCalculations(unittest.TestCase):
    """Tests for attendance percentage and at-risk calculations"""

    def calculate_percentage(self, attended, total):
        if total == 0:
            return 0
        return (attended / total) * 100

    def is_at_risk(self, percentage):
        return percentage < 75

    def test_attendance_percentage_correct(self):
        """Given 7 attended out of 10 sessions, percentage should be 70%"""
        result = self.calculate_percentage(7, 10)
        expected = 70.0
        passed = result == expected
        log_result('test_attendance_percentage_correct', passed, expected, result)
        self.assertEqual(result, expected)

    def test_full_attendance_is_100_percent(self):
        """Given 10 attended out of 10 sessions, percentage should be 100%"""
        result = self.calculate_percentage(10, 10)
        expected = 100.0
        passed = result == expected
        log_result('test_full_attendance_is_100_percent', passed, expected, result)
        self.assertEqual(result, expected)

    def test_zero_attendance_is_0_percent(self):
        """Given 0 attended out of 10 sessions, percentage should be 0%"""
        result = self.calculate_percentage(0, 10)
        expected = 0.0
        passed = result == expected
        log_result('test_zero_attendance_is_0_percent', passed, expected, result)
        self.assertEqual(result, expected)

    def test_student_below_75_is_at_risk(self):
        """Given attendance of 60%, student should be flagged as at risk"""
        percentage = self.calculate_percentage(6, 10)
        result = self.is_at_risk(percentage)
        expected = True
        passed = result == expected
        log_result('test_student_below_75_is_at_risk', passed, expected, result)
        self.assertTrue(result)

    def test_student_above_75_not_at_risk(self):
        """Given attendance of 80%, student should not be flagged as at risk"""
        percentage = self.calculate_percentage(8, 10)
        result = self.is_at_risk(percentage)
        expected = False
        passed = result == expected
        log_result('test_student_above_75_not_at_risk', passed, expected, result)
        self.assertFalse(result)

    def test_student_exactly_75_not_at_risk(self):
        """Given attendance of exactly 75%, student should not be flagged as at risk"""
        percentage = self.calculate_percentage(75, 100)
        result = self.is_at_risk(percentage)
        expected = False
        passed = result == expected
        log_result('test_student_exactly_75_not_at_risk', passed, expected, result)
        self.assertFalse(result)

    def test_student_at_74_is_at_risk(self):
        """Given attendance of 74%, student should be flagged as at risk"""
        percentage = self.calculate_percentage(74, 100)
        result = self.is_at_risk(percentage)
        expected = True
        passed = result == expected
        log_result('test_student_at_74_is_at_risk', passed, expected, result)
        self.assertTrue(result)


class TestFlaskDashboard(unittest.TestCase):
    """Tests for the Flask web dashboard"""

    def setUp(self):
        sys.path.insert(0, os.path.dirname(__file__))
        from app import app
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_dashboard_loads_successfully(self):
        """Given a request to the homepage, dashboard should return status 200"""
        response = self.client.get('/')
        expected = 200
        got = response.status_code
        passed = got == expected
        log_result('test_dashboard_loads_successfully', passed, expected, got)
        self.assertEqual(got, expected)

    def test_dashboard_contains_student_data(self):
        """Given a request to the homepage, response should contain student information"""
        response = self.client.get('/')
        expected = 'Student'
        got = 'Student found' if b'Student' in response.data else 'Student not found'
        passed = b'Student' in response.data
        log_result('test_dashboard_contains_student_data', passed, expected, got)
        self.assertIn(b'Student', response.data)

    def test_student_profile_loads_correctly(self):
        """Given a valid student ID, profile page should return status 200"""
        response = self.client.get('/student/1')
        expected = 200
        got = response.status_code
        passed = got == expected
        log_result('test_student_profile_loads_correctly', passed, expected, got)
        self.assertEqual(got, expected)

    def test_invalid_student_returns_404(self):
        """Given an invalid student ID, system should return status 404"""
        response = self.client.get('/student/9999')
        expected = 404
        got = response.status_code
        passed = got == expected
        log_result('test_invalid_student_returns_404', passed, expected, got)
        self.assertEqual(got, expected)

    def test_module_page_loads_correctly(self):
        """Given a valid module name, module page should return status 200"""
        response = self.client.get('/module/AI%20and%20Machine%20Learning')
        expected = 200
        got = response.status_code
        passed = got == expected
        log_result('test_module_page_loads_correctly', passed, expected, got)
        self.assertEqual(got, expected)


if __name__ == '__main__':
    print("=" * 60)
    print("ATTENDANCE SYSTEM - FUNCTIONAL TEST SUITE")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    unittest.main(verbosity=2)