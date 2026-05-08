import cv2

# Paths
model_path = 'training/trained_model.yml'
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'

# Load model and face detector
recogniser = cv2.face.LBPHFaceRecognizer_create()
recogniser.read(model_path)
face_cascade = cv2.CascadeClassifier(cascade_path)

print("Starting camera... look into the camera and press Q to quit")
print("Watch the confidence score - this tells us where to set the threshold")

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    grey = cv2.equalizeHist(grey)

    faces = face_cascade.detectMultiScale(grey, scaleFactor=1.05, minNeighbors=3, minSize=(50, 50))

    for (x, y, w, h) in faces:
        face_roi = grey[y:y+h, x:x+w]
        face_roi = cv2.resize(face_roi, (92, 112))

        predicted_label, confidence = recogniser.predict(face_roi)

        # Show the raw confidence score so we can find the right threshold
        label = f"Predicted: Student {predicted_label} | Confidence: {confidence:.1f}"
        cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 255), 2)

        # Also print to terminal
        print(f"Confidence: {confidence:.1f} (Student {predicted_label})")

    cv2.imshow("Confidence Check", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()