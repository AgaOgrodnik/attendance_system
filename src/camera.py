import cv2
import numpy as np
import sqlite3
from datetime import datetime

# --- PATHS ---
model_path = 'training/trained_model.yml'  # Path to the trained LBPH model
db_path = 'database/attendance.db'          # Path to the database
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'  # Built-in face detector

# --- SETTINGS ---
# Raised confidence threshold so the model is more lenient with printed photos
# LBPH: lower confidence = better match, higher confidence = worse match
# Printed photos may have slightly higher confidence scores than real faces
CONFIDENCE_THRESHOLD = 120  # Increased from 80 to accept printed photos

MODULE_ID = 1               # Which module session this is for
SESSION_NAME = 'AI and Machine Learning - Session 12'  # Session name

# Reduced required frames for printed photos - easier to hold still
REQUIRED_FRAMES = 5         # Reduced from 10 to 5 for printed photos

# --- LOAD MODEL ---
recogniser = cv2.face.LBPHFaceRecognizer_create()  # Create empty LBPH recogniser
recogniser.read(model_path)                         # Load trained model
print("Model loaded successfully")

# --- LOAD FACE DETECTOR ---
face_cascade = cv2.CascadeClassifier(cascade_path)

# --- CONNECT TO DATABASE ---
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# --- TRACKING ---
already_logged = []     # Students logged this session
frame_counter = {}      # Counts how many consecutive frames each student has been seen

print("Starting camera... Press Q to quit")
print(f"Confidence threshold: {CONFIDENCE_THRESHOLD}")
print(f"Required frames: {REQUIRED_FRAMES}")
print("TIP: Hold printed photo flat, well-lit, directly facing the camera")

# --- START CAMERA ---
cap = cv2.VideoCapture(0)  # 0 = default camera

# Increase camera resolution for better detection of printed photos
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to read from camera")
        break

    # Convert frame to greyscale
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Apply histogram equalisation to improve contrast
    # This helps with printed photos which may have uneven lighting
    grey = cv2.equalizeHist(grey)

    # Detect faces - tuned for printed photos:
    # scaleFactor=1.05: slower but more thorough scan (was 1.1)
    # minNeighbors=3: more lenient detection (was 5)
    # minSize=(50, 50): accepts smaller faces (was 80x80)
    faces = face_cascade.detectMultiScale(
        grey,
        scaleFactor=1.05,
        minNeighbors=3,
        minSize=(50, 50)
    )

    for (x, y, w, h) in faces:
        # Crop just the face from the frame
        face_roi = grey[y:y+h, x:x+w]

        # Resize face to match AT&T dataset dimensions (92x112)
        # This is important - the model was trained on this exact size
        face_roi = cv2.resize(face_roi, (92, 112))

        # Ask LBPH model to predict who this face belongs to
        predicted_label, confidence = recogniser.predict(face_roi)

        if confidence > CONFIDENCE_THRESHOLD:
            # Confidence too high = unknown face
            name = "Unknown"
            colour = (0, 0, 255)  # Red border
            frame_counter = {}    # Reset counter for unknown faces
        else:
            # Recognised face - increment frame counter
            if predicted_label not in frame_counter:
                frame_counter[predicted_label] = 0
            frame_counter[predicted_label] += 1

            # Only log after REQUIRED_FRAMES consecutive recognitions
            if frame_counter[predicted_label] >= REQUIRED_FRAMES and predicted_label not in already_logged:
                now = datetime.now()
                date = now.strftime('%Y-%m-%d')
                time = now.strftime('%H:%M:%S')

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
                        pass

            name = f"Student {predicted_label}"
            if predicted_label in already_logged:
                colour = (0, 200, 0)   # Green = already logged
                name = f"Student {predicted_label} - LOGGED"
            else:
                colour = (0, 165, 255)  # Orange = being verified
                frames_done = frame_counter.get(predicted_label, 0)
                name = f"Student {predicted_label} ({frames_done}/{REQUIRED_FRAMES})"

        # Draw rectangle around face
        cv2.rectangle(frame, (x, y), (x+w, y+h), colour, 2)

        # Display name and confidence score
        label = f"{name} | conf: {confidence:.0f}"
        cv2.putText(frame, label, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, colour, 2)

    # Show logged count in top left
    cv2.putText(frame, f"Logged: {len(already_logged)} students",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Show session name at bottom
    cv2.putText(frame, SESSION_NAME,
                (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # Show the live camera feed
    cv2.imshow("AI Attendance System - Live Camera", frame)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- CLEANUP ---
cap.release()
cv2.destroyAllWindows()
conn.close()

print(f"\nSession complete!")
print(f"Total students logged: {len(already_logged)}")