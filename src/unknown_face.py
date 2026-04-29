import cv2
import numpy as np
import os

print("Unknown face detection test started...")

# Paths
model_path = 'training/trained_model.yml'

# Load the trained model
recogniser = cv2.face.LBPHFaceRecognizer_create()
recogniser.read(model_path)
print("Model loaded successfully")

# Confidence threshold
# If confidence is ABOVE this number, face is rejected as unknown
CONFIDENCE_THRESHOLD = 100

def identify_face(image_path, actual_label=None):
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if image is None:
        print(f"Could not load image: {image_path}")
        return

    predicted_label, confidence = recogniser.predict(image)

    if confidence > CONFIDENCE_THRESHOLD:
        result = "UNKNOWN - rejected (confidence too low)"
        status = "✗"
    else:
        result = f"Identified as Student {predicted_label}"
        status = "✓"

    if actual_label:
        print(f"{status} Actual: Student {actual_label} → {result} (confidence: {confidence:.2f})")
    else:
        print(f"{status} {result} (confidence: {confidence:.2f})")

print("\n--- Testing known students ---")
# Test a few known students (these should be identified correctly)
known_tests = [
    ('data/att_faces/s1/9.pgm', 1),
    ('data/att_faces/s5/9.pgm', 5),
    ('data/att_faces/s20/9.pgm', 20),
]

for image_path, label in known_tests:
    identify_face(image_path, label)

print("\n--- Testing unknown faces ---")
# Simulate unknown faces by flipping known images
# In a real system this would be a face not in the database
unknown_tests = [
    'data/att_faces/s1/9.pgm',
    'data/att_faces/s10/9.pgm',
]

for image_path in unknown_tests:
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if image is not None:
        # Flip the image to simulate an unknown face
        flipped = cv2.flip(image, 1)
        temp_path = 'testing/temp_unknown.pgm'
        cv2.imwrite(temp_path, flipped)
        print(f"Testing flipped image of {image_path}:")
        identify_face(temp_path)

print("\n--- Confidence threshold summary ---")
print(f"Threshold set to: {CONFIDENCE_THRESHOLD}")
print("Faces with confidence BELOW threshold → accepted and identified")
print("Faces with confidence ABOVE threshold → rejected as unknown")
print("\nDone!")