import cv2
import numpy as np
import sqlite3
from datetime import datetime

# --- PATHS ---
model_path = 'training/trained_model.yml'  # Path to the trained LBPH model
db_path = 'database/attendance.db'          # Path to the database
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'  # Built-in Haar cascade face detector

# --- SETTINGS ---
# LBPH confidence works opposite to what you might expect:
# LOW confidence number = GOOD match (face is very similar to training data)
# HIGH confidence number = BAD match (face is very different)
CONFIDENCE_THRESHOLD = 80   # Faces with confidence above this value are rejected as unknown

MODULE_ID = 1               # Which module session this is for
SESSION_NAME = 'AI and Machine Learning - Session 11'  # Session name recorded in the database

# Number of consecutive frames a face must be recognised before attendance is logged
# This prevents false matches from a single frame
REQUIRED_FRAMES = 1

# --- LOAD MODEL ---
recogniser = cv2.face.LBPHFaceRecognizer_create()  # Create empty LBPH recogniser
recogniser.read(model_path)                         # Load the trained model from file
print("Model loaded successfully")

# --- LOAD FACE DETECTOR ---
# Haar cascade is a pre-trained detector that finds faces in images
face_cascade = cv2.CascadeClassifier(cascade_path)

# --- CONNECT TO DATABASE ---
conn = sqlite3.connect(db_path)   # Open connection to the database
cursor = conn.cursor()            # Create cursor to run SQL commands
# Clear previous records for this session so camera can be restarted without changing session name
cursor.execute("DELETE FROM attendance WHERE session_name = ?", (SESSION_NAME,))
conn.commit()
print(f"Previous records for '{SESSION_NAME}' cleared")

# --- TRACKING ---
already_logged = []     # List of student labels already logged this session - prevents duplicates
frame_counter = {}      # Counts consecutive frames each student has been recognised

print("Starting camera... Press Q to quit")
print(f"Confidence threshold: {CONFIDENCE_THRESHOLD}")
print(f"Required frames: {REQUIRED_FRAMES}")
print("TIP: Hold printed photo flat, well-lit, directly facing the camera")

# --- START CAMERA ---
cap = cv2.VideoCapture(0)  # 0 = default webcam

# Set camera resolution for better face detection
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while True:
    ret, frame = cap.read()   # Read one frame from the camera
    if not ret:
        print("Failed to read from camera")
        break

    # Convert frame to greyscale - LBPH requires greyscale images
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Apply histogram equalisation to improve contrast
    # Helps with printed photos which may have uneven lighting
    grey = cv2.equalizeHist(grey)

    # Detect faces in the frame
    # scaleFactor=1.03: thorough scan at multiple scales
    # minNeighbors=2: lenient detection to catch printed photos
    # minSize=(30,30): minimum face size to detect
    faces = face_cascade.detectMultiScale(
        grey,
        scaleFactor=1.03,
        minNeighbors=2,
        minSize=(30, 30)
    )

    for (x, y, w, h) in faces:
        # Crop just the face region from the frame
        face_roi = grey[y:y+h, x:x+w]

        # Resize face to match AT&T dataset dimensions (92x112 pixels)
        # Must match the size the model was trained on
        face_roi = cv2.resize(face_roi, (92, 112))

        # Ask the LBPH model to predict who this face belongs to
        # predicted_label = subject number (1-40), confidence = how certain the model is
        predicted_label, confidence = recogniser.predict(face_roi)

        if confidence > CONFIDENCE_THRESHOLD:
            # Confidence too high - face does not match anyone in the database
            name = "Unknown"
            colour = (0, 0, 255)  # Red border for unknown faces
            pass                  # Unknown face - do nothing, do not reset frame counter
        else:
            # Recognised face - increment this student's frame counter
            if predicted_label not in frame_counter:
                frame_counter[predicted_label] = 0
            frame_counter[predicted_label] += 1

            # Only log attendance after REQUIRED_FRAMES consecutive recognitions
            if frame_counter[predicted_label] >= REQUIRED_FRAMES and predicted_label not in already_logged:
                now = datetime.now()
                date = now.strftime('%Y-%m-%d')   # Format: 2026-05-14
                time = now.strftime('%H:%M:%S')   # Format: 14:35:22

                # Look up this student's database ID using their subject number
                cursor.execute('SELECT id FROM students WHERE subject_number = ?', (predicted_label,))
                student = cursor.fetchone()

                if student:
                    try:
                        # Insert attendance record into the database
                        cursor.execute('''
                            INSERT INTO attendance (student_id, module_id, session_name, date, time)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (student[0], MODULE_ID, SESSION_NAME, date, time))
                        conn.commit()                           # Save the record immediately
                        already_logged.append(predicted_label) # Mark this student as logged
                        print(f"✓ Student {predicted_label} logged at {time}")
                    except sqlite3.IntegrityError:
                        # UNIQUE constraint triggered - student already logged for this session
                        pass

            # Set display name and colour based on logging status
            name = f"Student {predicted_label}"
            if predicted_label in already_logged:
                colour = (0, 200, 0)   # Green = successfully logged
                name = f"Student {predicted_label} - LOGGED"
            else:
                colour = (0, 165, 255)  # Orange = recognised but waiting for required frames
                frames_done = frame_counter.get(predicted_label, 0)
                name = f"Student {predicted_label} ({frames_done}/{REQUIRED_FRAMES})"

        # Draw rectangle around the detected face
        cv2.rectangle(frame, (x, y), (x+w, y+h), colour, 2)

        # Display student name and confidence score above the rectangle
        label = f"{name} | conf: {confidence:.0f}"
        cv2.putText(frame, label, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, colour, 2)

    # Show how many students have been logged in the top left corner
    cv2.putText(frame, f"Logged: {len(already_logged)} students",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Show the session name at the bottom of the frame
    cv2.putText(frame, SESSION_NAME,
                (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # Display the live camera feed in a window
    cv2.imshow("AI Attendance System - Live Camera", frame)

    # Press Q to quit the camera
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- CLEANUP ---
cap.release()             # Release the camera
cv2.destroyAllWindows()   # Close all OpenCV windows
conn.close()              # Close the database connection

print(f"\nSession complete!")
print(f"Total students logged: {len(already_logged)}")