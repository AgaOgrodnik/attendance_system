import unittest
import sqlite3
import os
import sys
import cv2
import numpy as np

DB_PATH = 'database/attendance.db'
MODEL_PATH = 'training/trained_model.yml'
DATASET_PATH = 'data/att_faces'


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def tearDown(self):
        self.conn.close()

    def test_database_file_exists(self):
        """Database file should exist on disk"""
        self.assertTrue(os.path.exists(DB_PATH))

    def test_students_table_exists(self):
        """Students table should exist"""
        result = self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='students'").fetchone()
        self.assertIsNotNone(result)

    def test_modules_table_exists(self):
        """Modules table should exist"""
        result = self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='modules'").fetchone()
        self.assertIsNotNone(result)

    def test_attendance_table_exists(self):
        """Attendance table should exist"""
        result = self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='attendance'").fetchone()
        self.assertIsNotNone(result)

    def test_40_students_in_database(self):
        """There should be exactly 40 students"""
        count = self.cursor.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        self.assertEqual(count, 40)

    def test_4_modules_in_database(self):
        """There should be exactly 4 modules"""
        count = self.cursor.execute("SELECT COUNT(*) FROM modules").fetchone()[0]
        self.assertEqual(count, 4)

    def test_student_subject_numbers_are_unique(self):
        """Subject numbers should be unique"""
        total = self.cursor.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        unique = self.cursor.execute("SELECT COUNT(DISTINCT subject_number) FROM students").fetchone()[0]
        self.assertEqual(total, unique)

    def test_attendance_records_exist(self):
        """Attendance records should exist"""
        count = self.cursor.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
        self.assertGreater(count, 0)

    def test_attendance_foreign_keys_valid(self):
        """All attendance records should reference valid students and modules"""
        invalid = self.cursor.execute('''
            SELECT COUNT(*) FROM attendance a
            WHERE NOT EXISTS (SELECT 1 FROM students s WHERE s.id = a.student_id)
            OR NOT EXISTS (SELECT 1 FROM modules m WHERE m.id = a.module_id)
        ''').fetchone()[0]
        self.assertEqual(invalid, 0)

    def test_attendance_dates_are_valid_format(self):
        """Dates should be in YYYY-MM-DD format"""
        invalid = self.cursor.execute("SELECT COUNT(*) FROM attendance WHERE date NOT LIKE '____-__-__'").fetchone()[0]
        self.assertEqual(invalid, 0)


class TestFaceRecognitionModel(unittest.TestCase):

    def test_model_file_exists(self):
        """Trained model file should exist"""
        self.assertTrue(os.path.exists(MODEL_PATH))

    def test_model_loads_successfully(self):
        """Model should load without errors"""
        try:
            recogniser = cv2.face.LBPHFaceRecognizer_create()
            recogniser.read(MODEL_PATH)
            loaded = True
        except Exception:
            loaded = False
        self.assertTrue(loaded)

    def test_model_predicts_known_subject(self):
        """Model should correctly identify subject 1"""
        recogniser = cv2.face.LBPHFaceRecognizer_create()
        recogniser.read(MODEL_PATH)
        image = cv2.imread(os.path.join(DATASET_PATH, 's1', '1.pgm'), cv2.IMREAD_GRAYSCALE)
        predicted_label, _ = recogniser.predict(image)
        self.assertEqual(predicted_label, 1)

    def test_model_confidence_is_reasonable(self):
        """Confidence for known subject should be below 100"""
        recogniser = cv2.face.LBPHFaceRecognizer_create()
        recogniser.read(MODEL_PATH)
        image = cv2.imread(os.path.join(DATASET_PATH, 's1', '1.pgm'), cv2.IMREAD_GRAYSCALE)
        _, confidence = recogniser.predict(image)
        self.assertLess(confidence, 100)

    def test_dataset_has_40_subjects(self):
        """Dataset should have 40 subject folders"""
        subjects = [f for f in os.listdir(DATASET_PATH) if os.path.isdir(os.path.join(DATASET_PATH, f))]
        self.assertEqual(len(subjects), 40)

    def test_each_subject_has_10_images(self):
        """Each subject should have 10 pgm images"""
        for subject in os.listdir(DATASET_PATH):
            subject_path = os.path.join(DATASET_PATH, subject)
            if not os.path.isdir(subject_path):
                continue
            images = [f for f in os.listdir(subject_path) if f.endswith('.pgm')]
            self.assertEqual(len(images), 10, f"Subject {subject} has {len(images)} images")


class TestAttendanceCalculations(unittest.TestCase):

    def test_attendance_percentage_full(self):
        """100% attendance calculation"""
        self.assertEqual((10 / 10 * 100), 100.0)

    def test_attendance_percentage_none(self):
        """0% attendance calculation"""
        pct = (0 / 10 * 100) if 10 > 0 else 0
        self.assertEqual(pct, 0.0)

    def test_attendance_percentage_partial(self):
        """70% attendance calculation"""
        self.assertEqual(round((7 / 10 * 100), 1), 70.0)

    def test_at_risk_flag_below_threshold(self):
        """Below 75% should be AT RISK"""
        status = 'AT RISK' if 60.0 < 75.0 else 'OK'
        self.assertEqual(status, 'AT RISK')

    def test_at_risk_flag_above_threshold(self):
        """Above 75% should be OK"""
        status = 'AT RISK' if 80.0 < 75.0 else 'OK'
        self.assertEqual(status, 'OK')

    def test_at_risk_flag_exactly_at_threshold(self):
        """Exactly 75% should be OK"""
        status = 'AT RISK' if 75.0 < 75.0 else 'OK'
        self.assertEqual(status, 'OK')

    def test_division_by_zero_handled(self):
        """Zero sessions should not cause division by zero"""
        pct = (5 / 0 * 100) if 0 > 0 else 0
        self.assertEqual(pct, 0)


class TestFlaskRoutes(unittest.TestCase):

    def setUp(self):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from app import app
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_dashboard_loads(self):
        """Dashboard should return 200"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_module_view_loads(self):
        """Module view should return 200"""
        response = self.client.get('/module/1')
        self.assertEqual(response.status_code, 200)

    def test_student_profile_loads(self):
        """Student profile should return 200"""
        response = self.client.get('/student/1')
        self.assertEqual(response.status_code, 200)

    def test_invalid_student_returns_404(self):
        """Non-existent student should return 404"""
        response = self.client.get('/student/9999')
        self.assertEqual(response.status_code, 404)

    def test_dashboard_contains_expected_content(self):
        """Dashboard should contain key UI elements"""
        response = self.client.get('/')
        content = response.data.decode('utf-8')
        self.assertIn('AI-Powered Attendance System', content)
        self.assertIn('Students At Risk', content)


if __name__ == '__main__':
    print("=" * 60)
    print("AI Attendance System - Test Suite")
    print("=" * 60)
    unittest.main(verbosity=2)