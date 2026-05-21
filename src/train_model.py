import cv2        # OpenCV library for image processing and face recognition
import numpy as np  # NumPy for converting labels list to array
import os         # OS library for reading folders and file paths

print("Script started")

# Path to the AT&T dataset folder
dataset_path = 'data/att_faces'

# Path where the trained model will be saved
model_save_path = 'training/trained_model.yml'

# Empty lists to store face images and their corresponding labels
training_faces = []   # Will hold the greyscale face images for training
training_labels = []  # Will hold the subject number for each image

testing_faces = []    # Will hold face images reserved for testing
testing_labels = []   # Will hold subject numbers for test images

print(f"Looking in: {dataset_path}")
print(f"Folders found: {os.listdir(dataset_path)}")

# Loop through each subject folder in the dataset (s1 to s40)
for subject_folder in os.listdir(dataset_path):
    
    # Build the full path to this subject's folder
    subject_path = os.path.join(dataset_path, subject_folder)
    
    # Skip anything that is not a folder
    if not os.path.isdir(subject_path):
        continue
    
    # Extract the subject number from the folder name
    # e.g. folder "s10" becomes integer 10
    label = int(subject_folder[1:])
    print(f"Processing subject: {subject_folder}, label: {label}")
    
    # Loop through each image file in this subject's folder
    for image_file in os.listdir(subject_path):

        # Skip non-image files such as Thumbs.db created by Windows
        if not image_file.endswith('.pgm'):
            continue
        
        # Get the image number from the filename (e.g. "7.pgm" becomes 7)
        image_number = int(os.path.splitext(image_file)[0])
        
        # Build the full path to this image
        image_path = os.path.join(subject_path, image_file)
        
        # Load the image in greyscale - LBPH works on greyscale images
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        # Skip the image if it failed to load
        if image is None:
            print(f"Failed to load: {image_path}")
            continue
        
        # Images 1-8 go into the training set
        # Images 9-10 are reserved for testing
        if image_number <= 8:
            training_faces.append(image)
            training_labels.append(label)
        else:
            testing_faces.append(image)
            testing_labels.append(label)

print(f"Training images: {len(training_faces)}")
print(f"Testing images: {len(testing_faces)}")
print("Training the model...")

# Create the LBPH face recogniser
recogniser = cv2.face.LBPHFaceRecognizer_create()

# Train the model on the training images and their labels
# np.array converts the labels list to a NumPy array as required by OpenCV
recogniser.train(training_faces, np.array(training_labels))

# Save the trained model to a file so it can be loaded later
recogniser.save(model_save_path)

print(f"Model saved to {model_save_path}")