import cv2
import numpy as np
import sqlite3
from datetime import datetime

# --- PATHS ---
model_path = 'training/trained_model.yml'  # Path to the trained LBPH model
db_path = 'database/attendance.db'          # Path to the database
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'  # Built-in face detector

# --- SETTINGS ---
CONFIDENCE_THRESHOLD = 100  # Below this = recognised, above = unknown
MODULE_ID = 1               # Which module session this is for
SESSION_NAME = 'AI and Machine Learning - Session 12'  # Session name

# --- LOAD MODEL ---
recogniser = cv2.face.LBPHFaceRecognizer_create()  # Create empty LBPH recogniser
recogniser.read(model_path)                         # Load trained model
print("Model loaded successfully")

# --- LOAD FACE DETECTOR ---
# Haar cascade is a built-in OpenCV face detector
# It detects faces in the camera frame before passing them to LBPH
face_cascade = cv2.CascadeClassifier(cascade_path)

# --- CONNECT TO DATABASE ---
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# --- TRACKING ---
already_logged = []  # Keeps track of who has been logged this session

print("Starting camera... Press Q to quit")

# --- START CAMERA ---
cap = cv2.VideoCapture(0, cv2.CAP_ANY)  # 0 = default camera (DroidCam)

while True:
    # Read a frame from the camera
    ret, frame = cap.read()
    if not ret:
        print("Failed to read from camera")
        break

    # Convert frame to greyscale - LBPH requires greyscale images
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces in the frame
    # scaleFactor=1.1 means check multiple image sizes
    # minNeighbors=5 means face must be detected 5 times to be confirmed
    faces = face_cascade.detectMultiScale(grey, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))

    for (x, y, w, h) in faces:
        # Crop just the face from the frame
        face_roi = grey[y:y+h, x:x+w]

        # Ask LBPH model to predict who this face belongs to
        predicted_label, confidence = recogniser.predict(face_roi)

        if confidence > CONFIDENCE_THRESHOLD:
            # Confidence too high = unknown face
            name = "Unknown"
            colour = (0, 0, 255)  # Red border
        else:
            name = f"Student {predicted_label}"
            colour = (0, 200, 0)  # Green border

            # Log attendance if not already logged
            if predicted_label not in already_logged:
                now = datetime.now()
                date = now.strftime('%Y-%m-%d')
                time = now.strftime('%H:%M:%S')

                # Get student ID from database
                cursor.execute('SELECT id FROM students WHERE subject_number = ?', (predicted_label,))
                student = cursor.fetchone()

                if student:
                    try:
                        cursor.execute('''
                            INSERT INTO attendance (student_id, module_id, session_name, date, time)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (student[0], MODULE_ID, SESSION_NAME, date, time))
                        conn.commit()
                        already_logged.append(predicted_label)
                        print(f"✓ Student {predicted_label} logged at {time}")
                    except sqlite3.IntegrityError:
                        pass  # Already logged in database

        # Draw rectangle around detected face
        cv2.rectangle(frame, (x, y), (x+w, y+h), colour, 2)

        # Display name and confidence above the rectangle
        label = f"{name} ({confidence:.0f})"
        cv2.putText(frame, label, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)

    # Show how many students logged so far
    cv2.putText(frame, f"Logged: {len(already_logged)} students",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Show session name at bottom of frame
    cv2.putText(frame, SESSION_NAME,
                (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # Display the frame
    cv2.imshow("AI Attendance System - Live Camera", frame)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- CLEANUP ---
cap.release()              # Release the camera
cv2.destroyAllWindows()    # Close the window
conn.close()               # Close database connection

print(f"\nSession complete!")
print(f"Total students logged: {len(already_logged)}")