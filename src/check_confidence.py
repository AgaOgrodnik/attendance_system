# check_confidence.py
# This script was used during development to find the right confidence threshold.
# It opens the webcam and displays the raw confidence score for each detected face.
# This helped determine that a threshold of 93 was the most reliable value
# for the LBPH model trained on the AT&T dataset.
# This script is not part of the main system - it was a development tool only.

import cv2  # OpenCV - used for camera access, face detection and drawing on frames

# Path to the trained LBPH model file
model_path = 'training/trained_model.yml'

# Path to the Haar cascade face detector - this is built into OpenCV
# It detects faces in images using a pre-trained classifier
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'

# Create an empty LBPH recogniser and load the trained model into it
recogniser = cv2.face.LBPHFaceRecognizer_create()
recogniser.read(model_path)

# Load the Haar cascade face detector from file
face_cascade = cv2.CascadeClassifier(cascade_path)

print("Starting camera... look into the camera and press Q to quit")
print("Watch the confidence score - this tells us where to set the threshold")

# Open the default webcam (0 = first webcam connected to the computer)
cap = cv2.VideoCapture(0)

# Set the camera resolution to 1280x720 for better face detection
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Main loop - runs continuously until Q is pressed
while True:
    
    # Read one frame from the webcam
    # ret = True if the frame was read successfully, False if not
    ret, frame = cap.read()
    
    # If the frame failed to load, stop the loop
    if not ret:
        break

    # Convert the frame from colour to greyscale
    # LBPH requires greyscale images to work correctly
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Apply histogram equalisation to improve contrast
    # This helps the face detector work better with printed photos
    grey = cv2.equalizeHist(grey)

    # Detect faces in the greyscale frame
    # scaleFactor=1.05 - how much the image is scaled down at each step
    # minNeighbors=3 - how many neighbouring rectangles must confirm a face
    # minSize=(50,50) - minimum face size in pixels to detect
    faces = face_cascade.detectMultiScale(grey, scaleFactor=1.05, minNeighbors=3, minSize=(50, 50))

    # Loop through each face detected in the frame
    for (x, y, w, h) in faces:
        
        # Crop just the face region from the greyscale frame
        # x, y = top-left corner of the face rectangle
        # w, h = width and height of the face rectangle
        face_roi = grey[y:y+h, x:x+w]
        
        # Resize the face to 92x112 pixels - the same size as AT&T dataset images
        # The model was trained on this size so it must match
        face_roi = cv2.resize(face_roi, (92, 112))

        # Ask the model to predict who this face belongs to
        # predicted_label = subject number (1-40)
        # confidence = how certain the model is (lower = more certain)
        predicted_label, confidence = recogniser.predict(face_roi)

        # Display the confidence score on screen above the face rectangle
        label = f"Predicted: Student {predicted_label} | Confidence: {confidence:.1f}"
        cv2.putText(frame, label, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        
        # Draw a yellow rectangle around the detected face
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 255), 2)

        # Also print the confidence score to the terminal for reference
        print(f"Confidence: {confidence:.1f} (Student {predicted_label})")

    # Display the live camera feed in a window
    cv2.imshow("Confidence Check", frame)

    # Wait 1 millisecond for a key press
    # If Q is pressed, exit the loop
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release the webcam so other programs can use it
cap.release()

# Close all OpenCV windows
cv2.destroyAllWindows()