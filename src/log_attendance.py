import cv2                    # OpenCV - used for reading images and showing the visual window
import numpy as np            # NumPy - needed by OpenCV to handle image data
import os                     # OS - lets us navigate folders and check if files exist
import sqlite3                # SQLite3 - lets us connect to and write to the database
from datetime import datetime # DateTime - used to get the current date and time

print("Attendance logging started...")

# --- FILE PATHS ---
dataset_path = 'data/att_faces'       # Folder containing all 40 student image folders
model_path = 'training/trained_model.yml'  # The trained LBPH model we created with train_model.py
db_path = 'database/attendance.db'    # Our SQLite database file

# --- SESSION SETTINGS ---
# This tells the system which class session is being recorded
# Change the session number each time you run a new session
session_name = 'AI and Machine Learning - Session 11'
module_id = 1   # 1 = AI4001, 2 = DS4002, 3 = MW4003, 4 = DB4004

# --- LOAD THE TRAINED MODEL ---
recogniser = cv2.face.LBPHFaceRecognizer_create()  # Create an empty LBPH recogniser
recogniser.read(model_path)                         # Load our trained model into it
print("Model loaded successfully")

# --- CONNECT TO DATABASE ---
conn = sqlite3.connect(db_path)   # Open a connection to the database file
cursor = conn.cursor()            # Create a cursor - this is what we use to run SQL commands

# --- CONFIDENCE THRESHOLD ---
# LBPH confidence works opposite to what you might expect:
# LOW confidence number = GOOD match (face is very similar to training data)
# HIGH confidence number = BAD match (face is very different)
# So if confidence is ABOVE 100, we reject the face as unknown
CONFIDENCE_THRESHOLD = 100

# --- TRACKING ---
already_logged = []  # A list to remember who has already been logged this session
                     # Prevents the same student being logged twice

print(f"\nSession: {session_name}")
print(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
print("-" * 50)

# --- MAIN LOOP ---
# Goes through each subject folder (s1, s2, s3... s40) one at a time
for subject_folder in sorted(os.listdir(dataset_path)):
    # Build the full path to this subject's folder
    subject_path = os.path.join(dataset_path, subject_folder)
    
    # Skip anything that is not a folder (e.g. stray files)
    if not os.path.isdir(subject_path):
        continue

    # We use image 9 to simulate this student arriving at class
    # Images 1-8 were used for training, 9 and 10 for testing
    image_path = os.path.join(subject_path, '9.pgm')
    
    # Skip if image 9 does not exist for some reason
    if not os.path.exists(image_path):
        continue

    # Load the image in greyscale - LBPH requires greyscale images
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    
    # Skip if the image failed to load
    if image is None:
        continue

    # --- FACE RECOGNITION ---
    # Ask the model to predict who this face belongs to
    # predicted_label = the subject number the model thinks this is (1-40)
    # confidence = how certain the model is (lower = more certain)
    predicted_label, confidence = recogniser.predict(image)

    # --- VISUAL WINDOW ---
    # Convert greyscale image to colour so we can draw coloured text and borders
    display = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    
    # Resize to 200x200 pixels so it displays at a consistent size
    display = cv2.resize(display, (200, 200))

    # Decide what text and colour to show based on the result
    if confidence > CONFIDENCE_THRESHOLD:
        # Confidence too low - face does not match anyone in the database
        label_text = "UNKNOWN"
        colour = (0, 0, 255)        # Red (BGR format, not RGB)
    elif predicted_label in already_logged:
        # This student has already been logged today
        label_text = f"Student {predicted_label} (already logged)"
        colour = (0, 165, 255)      # Orange
    else:
        # Successful new identification
        label_text = f"Student {predicted_label} - LOGGED"
        colour = (0, 200, 0)        # Green

    # Draw the label text at the bottom of the image
    # Arguments: image, text, position, font, size, colour, thickness
    cv2.putText(display, label_text, (5, 185),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, colour, 1)
    
    # Draw a coloured border around the image
    # Arguments: image, top-left corner, bottom-right corner, colour, thickness
    cv2.rectangle(display, (0, 0), (199, 199), colour, 2)
    
    # Show the image in a window called "Attendance System - Face Recognition"
    cv2.imshow("Attendance System - Face Recognition", display)
    
    # Wait 300 milliseconds before moving to the next face
    # This gives you time to see each result during the demo
    cv2.waitKey(300)
    # --- END VISUAL WINDOW ---

    # --- LOGGING LOGIC ---
    # If confidence is too low, skip this face
    if confidence > CONFIDENCE_THRESHOLD:
        print(f"Face detected but confidence too low ({confidence:.2f}) - skipped")
        continue

    # If already logged this session, skip
    if predicted_label in already_logged:
        print(f"Student {predicted_label} already logged - skipped")
        continue

    # Get the current date and time to record with the attendance entry
    now = datetime.now()
    date = now.strftime('%Y-%m-%d')   # Format: 2026-04-29
    time = now.strftime('%H:%M:%S')   # Format: 14:35:22

    # Look up this student's database ID using their subject number
    cursor.execute('SELECT id FROM students WHERE subject_number = ?', (predicted_label,))
    student = cursor.fetchone()   # fetchone() returns one row, or None if not found

    if student:
        student_id = student[0]   # The database ID (different from subject number)
        
        try:
            # Insert a new attendance record into the database
            cursor.execute('''
                INSERT INTO attendance (student_id, module_id, session_name, date, time)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, module_id, session_name, date, time))
            # The ? marks are placeholders - SQLite fills them in safely
            # This prevents SQL injection attacks
            
            already_logged.append(predicted_label)  # Remember this student is done
            print(f"✓ Student {predicted_label} logged at {time}")
            
        except sqlite3.IntegrityError:
            # This happens if the UNIQUE constraint is triggered
            # i.e. this student already has a record for this session in the database
            print(f"Student {predicted_label} already in database for this session")

# --- CLEANUP ---
cv2.destroyAllWindows()   # Close the face recognition window
conn.commit()             # Save all the database changes
conn.close()              # Close the database connection

print("-" * 50)
print(f"\nAttendance logged for {len(already_logged)} students")
print("Done!")