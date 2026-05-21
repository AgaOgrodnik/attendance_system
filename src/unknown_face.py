# This script tests whether the system can correctly reject unknown faces.
# It tests two scenarios:
#   1. Known students - should be identified correctly
#   2. Flipped images - used to simulate unknown faces not in the database
# This demonstrates the limitation of LBPH - it always returns the closest match
# rather than truly rejecting unknown faces.

import cv2      # OpenCV - for loading images and running the LBPH model
import numpy as np  # NumPy - required by OpenCV for image data
import os       # OS - for file path operations

print("Unknown face detection test started...")

# Path to the trained LBPH model file
model_path = 'training/trained_model.yml'

# Create an empty LBPH recogniser and load the trained model into it
recogniser = cv2.face.LBPHFaceRecognizer_create()
recogniser.read(model_path)
print("Model loaded successfully")

# Confidence threshold for accepting or rejecting a face
# LBPH confidence works opposite to what you might expect:
# LOW confidence number = GOOD match (face is very similar to training data)
# HIGH confidence number = BAD match (face is very different)
# If confidence is ABOVE this number, the face is rejected as unknown
CONFIDENCE_THRESHOLD = 93

def identify_face(image_path, actual_label=None):
    # Load the image in greyscale - LBPH requires greyscale images
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    
    # Skip if the image failed to load
    if image is None:
        print(f"Could not load image: {image_path}")
        return
    
    # Ask the model to predict who this face belongs to
    # predicted_label = subject number the model thinks this is
    # confidence = how certain the model is (lower = more certain)
    predicted_label, confidence = recogniser.predict(image)
    
    # Decide whether to accept or reject this face based on the threshold
    if confidence > CONFIDENCE_THRESHOLD:
        result = "UNKNOWN - rejected (confidence too low)"
        status = "✗"
    else:
        result = f"Identified as Student {predicted_label}"
        status = "✓"
    
    # Print the result with the actual label if provided
    if actual_label:
        print(f"{status} Actual: Student {actual_label} → {result} (confidence: {confidence:.2f})")
    else:
        print(f"{status} {result} (confidence: {confidence:.2f})")

print("\n--- Testing known students ---")

# Test three known students - these should all be identified correctly
known_tests = [
    ('data/att_faces/s1/9.pgm', 1),
    ('data/att_faces/s5/9.pgm', 5),
    ('data/att_faces/s20/9.pgm', 20),
]

for image_path, label in known_tests:
    identify_face(image_path, label)

print("\n--- Testing unknown faces ---")

# Simulate unknown faces by flipping known images horizontally
# In a real system this would be a face that is not in the database at all
# Flipping changes the image enough to potentially confuse the model
unknown_tests = [
    'data/att_faces/s1/9.pgm',
    'data/att_faces/s10/9.pgm',
]

for image_path in unknown_tests:
    # Load the original image
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    
    if image is not None:
        # Flip the image horizontally to simulate an unknown face
        # 1 = flip horizontally, 0 = flip vertically, -1 = flip both
        flipped = cv2.flip(image, 1)
        
        # Save the flipped image to a temporary file for testing
        temp_path = 'testing/temp_unknown.pgm'
        cv2.imwrite(temp_path, flipped)
        
        print(f"Testing flipped image of {image_path}:")
        identify_face(temp_path)

print("\n--- Confidence threshold summary ---")
print(f"Threshold set to: {CONFIDENCE_THRESHOLD}")
print("Faces with confidence BELOW threshold → accepted and identified")
print("Faces with confidence ABOVE threshold → rejected as unknown")
print("\nDone!")