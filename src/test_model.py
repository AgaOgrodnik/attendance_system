from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import cv2
import numpy as np
import os

print("Testing started")

# Paths
dataset_path = 'data/att_faces'
model_path = 'training/trained_model.yml'

# Load the trained model
recogniser = cv2.face.LBPHFaceRecognizer_create()
recogniser.read(model_path)
print("Model loaded successfully")

# Counters
correct = 0
incorrect = 0
total = 0

actual_labels = []
predicted_labels = []

# Loop through all subject folders
for subject_folder in os.listdir(dataset_path):
    subject_path = os.path.join(dataset_path, subject_folder)

    if not os.path.isdir(subject_path):
        continue

    # Get the actual label from folder name
    actual_label = int(subject_folder[1:])

    # Only test on images 9 and 10
    for image_file in os.listdir(subject_path):
        if not image_file.endswith(".pgm"):
            continue

        image_number = int(os.path.splitext(image_file)[0])

        if image_number not in [9, 10]:
            continue

        image_path = os.path.join(subject_path, image_file)
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

        if image is None:
            continue

        # Predict who this face belongs to
        predicted_label, confidence = recogniser.predict(image)
        actual_labels.append(actual_label)
        predicted_labels.append(predicted_label)    

        total += 1

        if predicted_label == actual_label:
            correct += 1
            print(f"✓ Subject {actual_label}, Image {image_number} → Correctly identified (confidence: {confidence:.2f})")
        else:
            incorrect += 1
            print(f"✗ Subject {actual_label}, Image {image_number} → Incorrectly identified as {predicted_label} (confidence: {confidence:.2f})")

# Print summary
print(f"\n--- Results ---")
print(f"Total tested: {total}")
print(f"Correct: {correct}")
print(f"Incorrect: {incorrect}")
print(f"Accuracy: {(correct/total)*100:.2f}%")
print("\n--- Detailed Metrics ---")
print(classification_report(actual_labels, predicted_labels, zero_division=0))
print("\n--- Confusion Matrix ---")
print(confusion_matrix(actual_labels, predicted_labels))
cm = confusion_matrix(actual_labels, predicted_labels)
plt.figure(figsize=(12, 10))
sns.heatmap(cm, annot=False, cmap='Blues')
plt.title('Confusion Matrix - LBPH Face Recognition')
plt.ylabel('Actual Subject')
plt.xlabel('Predicted Subject')
plt.tight_layout()
plt.savefig('testing/confusion_matrix.png', dpi=150)
print("Confusion matrix saved to testing/confusion_matrix.png")