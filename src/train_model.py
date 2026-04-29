import cv2
import numpy as np
import os

print("Script started")

# Paths
dataset_path = 'data/att_faces'
model_save_path = 'training/trained_model.yml'

training_faces = []
training_labels = []
testing_faces = []
testing_labels = []

print(f"Looking in: {dataset_path}")
print(f"Folders found: {os.listdir(dataset_path)}")

# Loop through all 40 subject folders
for subject_folder in os.listdir(dataset_path):
    subject_path = os.path.join(dataset_path, subject_folder)
    
    if not os.path.isdir(subject_path):
        continue
    
    label = int(subject_folder[1:])
    print(f"Processing subject: {subject_folder}, label: {label}")
    
    for image_file in os.listdir(subject_path):
        image_number = int(os.path.splitext(image_file)[0])
        image_path = os.path.join(subject_path, image_file)
        
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        if image is None:
            print(f"Failed to load: {image_path}")
            continue
        
        if image_number <= 8:
            training_faces.append(image)
            training_labels.append(label)
        else:
            testing_faces.append(image)
            testing_labels.append(label)

print(f"Training images: {len(training_faces)}")
print(f"Testing images: {len(testing_faces)}")

print("Training the model...")
recogniser = cv2.face.LBPHFaceRecognizer_create()
recogniser.train(training_faces, np.array(training_labels))

recogniser.save(model_save_path)
print(f"Model saved to {model_save_path}")
