# test_model.py
# This script evaluates the accuracy of the trained LBPH face recognition model.
# Images 9 and 10 for each subject are used as the test set (80 images total).
# These images were withheld from training, so the model has never seen them before.
# The script calculates accuracy, precision, recall, F1 score, and a confusion matrix.

from sklearn.metrics import classification_report, confusion_matrix  # For calculating evaluation metrics
import matplotlib.pyplot as plt  # For creating the confusion matrix chart
import seaborn as sns             # For styling the confusion matrix as a heatmap
import cv2                        # OpenCV - for loading images and running the LBPH model
import numpy as np                # NumPy - required by OpenCV for image data
import os                         # OS - for navigating folders and file paths

print("Testing started")

# Path to the AT&T dataset folder
dataset_path = 'data/att_faces'

# Path to the trained LBPH model file
model_path = 'training/trained_model.yml'

# Load the trained LBPH model from file
recogniser = cv2.face.LBPHFaceRecognizer_create()  # Create an empty LBPH recogniser
recogniser.read(model_path)                         # Load the saved model into it
print("Model loaded successfully")

# Counters to track correct and incorrect predictions
correct = 0
incorrect = 0
total = 0

# Lists to store actual and predicted labels for each test image
# These are used to calculate precision, recall, F1 score and confusion matrix
actual_labels = []      # The real subject number for each test image
predicted_labels = []   # What the model predicted for each test image

# Loop through each subject folder in the dataset (s1 to s40)
for subject_folder in os.listdir(dataset_path):
    subject_path = os.path.join(dataset_path, subject_folder)
    
    # Skip anything that is not a folder
    if not os.path.isdir(subject_path):
        continue
    
    # Extract the subject number from the folder name (e.g. "s10" becomes 10)
    actual_label = int(subject_folder[1:])
    
    # Loop through each image file in this subject's folder
    for image_file in os.listdir(subject_path):
        
        # Skip non-image files such as Thumbs.db
        if not image_file.endswith(".pgm"):
            continue
        
        # Get the image number from the filename (e.g. "9.pgm" becomes 9)
        image_number = int(os.path.splitext(image_file)[0])
        
        # Only test on images 9 and 10 - these were withheld from training
        if image_number not in [9, 10]:
            continue
        
        # Build the full path to this image
        image_path = os.path.join(subject_path, image_file)
        
        # Load the image in greyscale - LBPH requires greyscale images
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        # Skip if the image failed to load
        if image is None:
            continue
        
        # Ask the model to predict who this face belongs to
        # predicted_label = the subject number the model thinks this is
        # confidence = how certain the model is (lower = more certain)
        predicted_label, confidence = recogniser.predict(image)
        
        # Record the actual and predicted labels for metric calculation
        actual_labels.append(actual_label)
        predicted_labels.append(predicted_label)
        
        total += 1
        
        # Check if the prediction was correct
        if predicted_label == actual_label:
            correct += 1
            print(f"✓ Subject {actual_label}, Image {image_number} → Correctly identified (confidence: {confidence:.2f})")
        else:
            incorrect += 1
            print(f"✗ Subject {actual_label}, Image {image_number} → Incorrectly identified as {predicted_label} (confidence: {confidence:.2f})")

# Print overall accuracy results
print(f"\n--- Results ---")
print(f"Total tested: {total}")
print(f"Correct: {correct}")
print(f"Incorrect: {incorrect}")
print(f"Accuracy: {(correct/total)*100:.2f}%")

# Print detailed metrics using sklearn
# zero_division=0 suppresses warnings for subjects with no predicted samples
print("\n--- Detailed Metrics ---")
print(classification_report(actual_labels, predicted_labels, zero_division=0))

# Print the confusion matrix as a grid of numbers
print("\n--- Confusion Matrix ---")
print(confusion_matrix(actual_labels, predicted_labels))

# Generate and save the confusion matrix as a heatmap image
cm = confusion_matrix(actual_labels, predicted_labels)
plt.figure(figsize=(12, 10))
sns.heatmap(cm, annot=False, cmap='Blues')  # annot=False hides numbers as the matrix is 40x40
plt.title('Confusion Matrix - LBPH Face Recognition')
plt.ylabel('Actual Subject')
plt.xlabel('Predicted Subject')
plt.tight_layout()
plt.savefig('testing/confusion_matrix.png', dpi=150)  # Save the image to the testing folder
print("Confusion matrix saved to testing/confusion_matrix.png")