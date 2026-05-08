import unittest      # Python's built-in testing framework - allows us to create and run tests
import sqlite3       # Library for working with SQLite databases - used to check attendance records
import os            # Library for file and folder path operations - used to find database and model files
import sys           # Library for system operations - used to add src folder to Python path
from datetime import datetime  # Used to get today's date and time for the test log

# ============================================================
# ATTENDANCE SYSTEM - FUNCTIONAL TEST SUITE
# Author: Agnieszka Ogrodnik
# Date: 2026-05-08
# 
# This file contains boundary value tests for the attendance system.
# Tests follow the Mid, Min, Max, Min+1, Max-1, Boundary style
# used in software testing to check that values at and around
# boundaries behave correctly.
#
# Test Classes:
#   1. TestAttendancePercentage  - tests percentage calculation
#   2. TestAtRiskThreshold       - tests the 75% at-risk boundary
#   3. TestConfidenceThreshold   - tests the face recognition boundary
#   4. TestDuplicatePrevention   - tests database duplicate prevention
# ============================================================


# --- LOG FILE SETUP -----------------------------------------
# This section sets up a log file to record test results.
# The log file is saved one level up from the src folder.
# Each test writes a [PASS] or [FAIL] line to this log.
log_path = os.path.join(os.path.dirname(__file__), '..', 'test_log.txt')
log_lines = []  # Empty list to collect log lines during testing


def log_result(test_name, passed, expected, got):
    """
    Records the result of a single test to the log list.
    
    Parameters:
        test_name (str): Name of the test being recorded
        passed (bool): True if the test passed, False if it failed
        expected: The value we expected the function to return
        got: The value the function actually returned
    """
    status = "PASS" if passed else "FAIL"  # Convert boolean to PASS/FAIL label
    line = f"[{status}] {test_name} | Expected: {expected} | Got: {got}"
    log_lines.append(line)   # Add this result to our list
    print(line)              # Also print to terminal so we can see it while running


def save_log():
    """
    Writes all collected log lines to the test_log.txt file.
    Called once at the end after all tests have run.
    """
    with open(log_path, 'w') as f:
        f.write("ATTENDANCE SYSTEM - TEST LOG\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        for line in log_lines:
            f.write(line + "\n")  # Write each result on a new line


# --- HELPER FUNCTIONS ---------------------------------------
# These functions mirror the logic used in the main system.
# We test these functions directly rather than the full system
# so that each test is isolated and easy to understand.

def calculate_percentage(attended, total):
    """
    Calculates the attendance percentage for a student.
    
    Parameters:
        attended (int): Number of sessions the student attended
        total (int): Total number of sessions that took place
    
    Returns:
        float: Attendance percentage (0.0 to 100.0)
               Returns 0 if total is 0 to avoid division by zero error
    """
    if total == 0:
        return 0   # Avoid dividing by zero - return 0% if no sessions exist
    return round((attended / total) * 100, 2)  # Round to 2 decimal places


def is_at_risk(percentage):
    """
    Determines whether a student is at risk based on their attendance percentage.
    The at-risk threshold is 75% - students below this are flagged.
    
    Parameters:
        percentage (float): The student's attendance percentage
    
    Returns:
        bool: True if the student is at risk (below 75%), False otherwise
    """
    return percentage < 75  # Returns True if below threshold, False if at or above


def is_valid_confidence(confidence):
    """
    Determines whether a face recognition confidence score represents a valid match.
    In LBPH, a LOWER confidence score means a BETTER match.
    The threshold is 100 - scores below 100 are accepted as valid matches.
    
    Parameters:
        confidence (float): The confidence score returned by the LBPH model
    
    Returns:
        bool: True if the score is a good match (below 100), False if rejected
    """
    return confidence < 100  # Returns True if good match, False if unknown face


# ============================================================
# TEST CLASS 1: ATTENDANCE PERCENTAGE CALCULATION
#
# Tests the calculate_percentage() function.
# This function is used by the dashboard to show each student's
# attendance percentage per module.
#
# Field being tested: number of sessions attended (0 to total)
# Total sessions used in tests: 10 (same as in the system)
# ============================================================

class TestAttendancePercentage(unittest.TestCase):

    # Good test data declared at class level so all tests can use it.
    # This means we only need to change it in one place if the system changes.
    total_sessions = 10  # Total number of sessions - used across all tests in this class

    def test_mid(self):
        """
        Mid value test: 5 out of 10 sessions attended.
        Tests a typical value in the middle of the valid range.
        Expected result: 50.0%
        """
        result = calculate_percentage(5, self.total_sessions)  # Call function with mid value
        expected = 50.0                                         # We expect exactly 50%
        passed = result == expected                             # Check if result matches expected
        log_result("TestAttendancePercentage - Mid", passed, expected, result)
        self.assertEqual(result, expected)  # Test fails if result is not exactly 50.0

    def test_min(self):
        """
        Minimum value test: 0 sessions attended out of 10.
        Tests the lowest possible valid input.
        Expected result: 0.0%
        """
        result = calculate_percentage(0, self.total_sessions)
        expected = 0.0
        passed = result == expected
        log_result("TestAttendancePercentage - Min", passed, expected, result)
        self.assertEqual(result, expected)

    def test_max(self):
        """
        Maximum value test: 10 sessions attended out of 10.
        Tests the highest possible valid input (full attendance).
        Expected result: 100.0%
        """
        result = calculate_percentage(10, self.total_sessions)
        expected = 100.0
        passed = result == expected
        log_result("TestAttendancePercentage - Max", passed, expected, result)
        self.assertEqual(result, expected)

    def test_min_plus_one(self):
        """
        Min+1 test: 1 session attended out of 10.
        Tests one step above the minimum.
        Expected result: 10.0%
        """
        result = calculate_percentage(1, self.total_sessions)
        expected = 10.0
        passed = result == expected
        log_result("TestAttendancePercentage - Min+1", passed, expected, result)
        self.assertEqual(result, expected)

    def test_max_minus_one(self):
        """
        Max-1 test: 9 sessions attended out of 10.
        Tests one step below the maximum.
        Expected result: 90.0%
        """
        result = calculate_percentage(9, self.total_sessions)
        expected = 90.0
        passed = result == expected
        log_result("TestAttendancePercentage - Max-1", passed, expected, result)
        self.assertEqual(result, expected)

    def test_invalid_negative(self):
        """
        Invalid data test: negative number of sessions attended (-1).
        This is not a valid input - a student cannot attend -1 sessions.
        Expected result: a negative percentage (shows the input was invalid)
        """
        result = calculate_percentage(-1, self.total_sessions)
        passed = result < 0  # A negative result tells us the input was invalid
        log_result("TestAttendancePercentage - Invalid (negative attended)", passed, "negative value", result)
        self.assertLess(result, 0)  # Test passes if result is less than 0

    def test_invalid_zero_total(self):
        """
        Invalid data test: zero total sessions.
        This would cause a division by zero error without protection.
        Expected result: 0 (the function handles this safely)
        """
        result = calculate_percentage(5, 0)  # 5 attended but 0 total - invalid situation
        expected = 0
        passed = result == expected
        log_result("TestAttendancePercentage - Invalid (zero total sessions)", passed, expected, result)
        self.assertEqual(result, expected)  # System should return 0 rather than crashing


# ============================================================
# TEST CLASS 2: AT-RISK THRESHOLD
#
# Tests the is_at_risk() function.
# This function is used by the dashboard to flag students whose
# attendance has dropped below the required 75% threshold.
# These students are highlighted in red on the dashboard.
#
# Boundary being tested: 75%
#   - Below 75%: student IS at risk (True)
#   - 75% and above: student is NOT at risk (False)
# ============================================================

class TestAtRiskThreshold(unittest.TestCase):

    def test_mid(self):
        """
        Mid value test: 50% attendance.
        Well below the threshold - student should definitely be at risk.
        Expected result: True (at risk)
        """
        result = is_at_risk(50)  # 50% is in the middle of the range
        log_result("TestAtRiskThreshold - Mid (50%)", result == True, True, result)
        self.assertNotEqual(result, False)  # Result must NOT be False - it must be True

    def test_min(self):
        """
        Minimum value test: 0% attendance.
        Student has attended no sessions - definitely at risk.
        Expected result: True (at risk)
        """
        result = is_at_risk(0)
        log_result("TestAtRiskThreshold - Min (0%)", result == True, True, result)
        self.assertNotEqual(result, False)

    def test_max(self):
        """
        Maximum value test: 100% attendance.
        Student has attended every session - should NOT be at risk.
        Expected result: False (not at risk)
        """
        result = is_at_risk(100)
        log_result("TestAtRiskThreshold - Max (100%)", result == False, False, result)
        self.assertEqual(result, False)  # Result must be exactly False

    def test_boundary(self):
        """
        Boundary test: exactly 75% attendance.
        This is the exact threshold value - student should NOT be at risk.
        Expected result: False (not at risk)
        """
        result = is_at_risk(75)  # Exactly on the boundary
        log_result("TestAtRiskThreshold - Boundary (75%)", result == False, False, result)
        self.assertEqual(result, False)

    def test_boundary_minus_one(self):
        """
        Boundary-1 test: 74% attendance.
        One percent below the threshold - student SHOULD be at risk.
        Expected result: True (at risk)
        """
        result = is_at_risk(74)  # Just below the boundary
        log_result("TestAtRiskThreshold - Boundary-1 (74%)", result == True, True, result)
        self.assertNotEqual(result, False)

    def test_boundary_plus_one(self):
        """
        Boundary+1 test: 76% attendance.
        One percent above the threshold - student should NOT be at risk.
        Expected result: False (not at risk)
        """
        result = is_at_risk(76)  # Just above the boundary
        log_result("TestAtRiskThreshold - Boundary+1 (76%)", result == False, False, result)
        self.assertEqual(result, False)

    def test_invalid_above_100(self):
        """
        Invalid data test: 150% attendance.
        This is not a valid percentage - cannot attend more than 100%.
        Expected result: False (treated as not at risk since value is high)
        """
        result = is_at_risk(150)  # Invalid - above 100%
        log_result("TestAtRiskThreshold - Invalid (150%)", result == False, False, result)
        self.assertEqual(result, False)

    def test_invalid_negative(self):
        """
        Invalid data test: -10% attendance.
        This is not a valid percentage - cannot be negative.
        Expected result: True (negative is below 75 so treated as at risk)
        """
        result = is_at_risk(-10)  # Invalid - negative percentage
        log_result("TestAtRiskThreshold - Invalid (-10%)", result == True, True, result)
        self.assertNotEqual(result, False)


# ============================================================
# TEST CLASS 3: CONFIDENCE THRESHOLD (face recognition)
#
# Tests the is_valid_confidence() function.
# This function decides whether the LBPH model has recognised
# a face well enough to log their attendance.
#
# Important: In LBPH, LOWER confidence = BETTER match.
# A score of 0 means a perfect match.
# A score above 100 means the face is not recognised.
#
# Boundary being tested: 100
#   - Below 100: face IS recognised (True)
#   - 100 and above: face is NOT recognised / unknown (False)
# ============================================================

class TestConfidenceThreshold(unittest.TestCase):

    def test_mid(self):
        """
        Mid value test: confidence score of 50.
        A score of 50 is a reasonable match - should be accepted.
        Expected result: True (valid match)
        """
        result = is_valid_confidence(50)  # Mid value between 0 and 100
        log_result("TestConfidenceThreshold - Mid (50)", result == True, True, result)
        self.assertEqual(result, True)

    def test_min(self):
        """
        Minimum value test: confidence score of 0.
        A score of 0 means a perfect match - definitely should be accepted.
        Expected result: True (valid match)
        """
        result = is_valid_confidence(0)  # Perfect match
        log_result("TestConfidenceThreshold - Min (0)", result == True, True, result)
        self.assertEqual(result, True)

    def test_boundary(self):
        """
        Boundary test: confidence score of exactly 100.
        At the threshold - face should be rejected as unknown.
        Expected result: False (not a valid match)
        """
        result = is_valid_confidence(100)  # Exactly on the boundary
        log_result("TestConfidenceThreshold - Boundary (100)", result == False, False, result)
        self.assertEqual(result, False)

    def test_boundary_minus_one(self):
        """
        Boundary-1 test: confidence score of 99.
        Just below the threshold - face should be accepted.
        Expected result: True (valid match)
        """
        result = is_valid_confidence(99)  # Just below the boundary
        log_result("TestConfidenceThreshold - Boundary-1 (99)", result == True, True, result)
        self.assertEqual(result, True)

    def test_boundary_plus_one(self):
        """
        Boundary+1 test: confidence score of 101.
        Just above the threshold - face should be rejected.
        Expected result: False (not a valid match)
        """
        result = is_valid_confidence(101)  # Just above the boundary
        log_result("TestConfidenceThreshold - Boundary+1 (101)", result == False, False, result)
        self.assertEqual(result, False)

    def test_max(self):
        """
        Maximum value test: confidence score of 200.
        A very high score means a very poor match - should be rejected.
        Expected result: False (not a valid match)
        """
        result = is_valid_confidence(200)  # Very poor match
        log_result("TestConfidenceThreshold - Max (200)", result == False, False, result)
        self.assertEqual(result, False)

    def test_invalid_negative(self):
        """
        Invalid data test: negative confidence score (-1).
        LBPH never produces negative scores, so this is invalid input.
        Expected result: True (negative is below 100 so treated as valid)
        """
        result = is_valid_confidence(-1)  # Invalid - LBPH never produces negative scores
        log_result("TestConfidenceThreshold - Invalid (negative)", result == True, True, result)
        self.assertEqual(result, True)


# ============================================================
# TEST CLASS 4: DUPLICATE PREVENTION
#
# Tests that the database correctly prevents the same student
# from being logged twice in the same session.
# This uses the UNIQUE constraint on the attendance table
# which was set up in database.py.
#
# The INSERT OR IGNORE command is used - if a duplicate is
# detected, it is silently ignored rather than causing an error.
# ============================================================

class TestDuplicatePrevention(unittest.TestCase):

    def setUp(self):
        """
        setUp runs automatically before each test in this class.
        It opens a connection to the real attendance database
        so we can test actual database behaviour.
        """
        db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'attendance.db')
        self.conn = sqlite3.connect(db_path)      # Open database connection
        self.cursor = self.conn.cursor()           # Create cursor to run SQL commands

    def tearDown(self):
        """
        tearDown runs automatically after each test in this class.
        It removes any test records we inserted and closes the connection.
        This keeps the database clean between tests.
        """
        # Remove all records inserted during testing
        self.cursor.execute("DELETE FROM attendance WHERE session_name='TEST_SESSION'")
        self.cursor.execute("DELETE FROM attendance WHERE session_name='TEST_SESSION_2'")
        self.conn.commit()   # Save the deletions
        self.conn.close()    # Close the database connection

    def test_first_record_inserted(self):
        """
        Tests that the first attendance record for a student is inserted correctly.
        Expected result: 1 record in the database
        """
        # Insert one attendance record for student 1 in TEST_SESSION
        # module_id=1 refers to the first module in the modules table
        self.cursor.execute(
            "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
            (1, 1, 'TEST_SESSION', '2026-05-08', '10:00:00')
        )
        self.conn.commit()  # Save the insert

        # Count how many records exist for this student in this session
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name='TEST_SESSION'"
        )
        count = self.cursor.fetchone()[0]  # Get the count number
        expected = 1                        # We expect exactly 1 record
        passed = count == expected
        log_result("TestDuplicatePrevention - First record inserted", passed, expected, count)
        self.assertEqual(count, expected)

    def test_duplicate_record_rejected(self):
        """
        Tests that inserting the same record twice only results in one record.
        The UNIQUE constraint in the database should reject the second insert.
        Expected result: still only 1 record despite 2 insert attempts
        """
        # Try to insert the same record twice
        for _ in range(2):
            self.cursor.execute(
                "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
                (1, 1, 'TEST_SESSION', '2026-05-08', '10:00:00')
            )
        self.conn.commit()

        # Count records - should still be just 1
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name='TEST_SESSION'"
        )
        count = self.cursor.fetchone()[0]
        expected = 1   # Only 1 record despite 2 attempts
        passed = count == expected
        log_result("TestDuplicatePrevention - Duplicate rejected", passed, expected, count)
        self.assertEqual(count, expected)

    def test_different_students_same_session(self):
        """
        Tests that two different students can both be logged in the same session.
        The unique constraint is per student+session, not just per session.
        Expected result: 2 records (one per student)
        """
        # Insert records for student 1 and student 2 in the same session
        for student_id in [1, 2]:
            self.cursor.execute(
                "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
                (student_id, 1, 'TEST_SESSION', '2026-05-08', '10:00:00')
            )
        self.conn.commit()

        # Count total records in this session - should be 2
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE session_name='TEST_SESSION'"
        )
        count = self.cursor.fetchone()[0]
        expected = 2   # One record per student
        passed = count == expected
        log_result("TestDuplicatePrevention - Different students same session", passed, expected, count)
        self.assertEqual(count, expected)

    def test_same_student_different_sessions(self):
        """
        Tests that the same student can be logged in two different sessions.
        Students attend multiple sessions so this must be allowed.
        Expected result: 2 records (one per session)
        """
        # Insert records for student 1 in two different sessions
        for session in ['TEST_SESSION', 'TEST_SESSION_2']:
            self.cursor.execute(
                "INSERT OR IGNORE INTO attendance (student_id, module_id, session_name, date, time) VALUES (?,?,?,?,?)",
                (1, 1, session, '2026-05-08', '10:00:00')
            )
        self.conn.commit()

        # Count records for student 1 across both sessions
        self.cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id=1 AND session_name IN ('TEST_SESSION','TEST_SESSION_2')"
        )
        count = self.cursor.fetchone()[0]
        expected = 2   # Two records - one per session
        passed = count == expected
        log_result("TestDuplicatePrevention - Same student different sessions", passed, expected, count)
        self.assertEqual(count, expected)


# ============================================================
# MAIN - runs when you execute this file directly
# Runs all test classes in order and saves the log file
# ============================================================

if __name__ == '__main__':
    print("=" * 60)
    print("ATTENDANCE SYSTEM - TEST SUITE")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60 + "\n")

    # Load all test classes into one suite so they run together
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestAttendancePercentage))   # Percentage tests
    suite.addTests(loader.loadTestsFromTestCase(TestAtRiskThreshold))        # At-risk threshold tests
    suite.addTests(loader.loadTestsFromTestCase(TestConfidenceThreshold))    # Confidence threshold tests
    suite.addTests(loader.loadTestsFromTestCase(TestDuplicatePrevention))    # Database duplicate tests

    # Run all tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)

    # Save all results to test_log.txt
    save_log()
    print(f"\nTest log saved to: test_log.txt")