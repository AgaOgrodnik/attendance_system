# AI-Powered Student Attendance System Using Facial Recognition

**BSc Computer Science Final Year Project**  
De Montfort University  
Student: Agnieszka Ogrodnik (P2788876)  
Supervisor: Stuart O'Connor  

## Project Overview

This system automates student attendance recording using facial recognition technology. It identifies students via a webcam, logs attendance to a SQLite database, and displays statistics on a Flask web dashboard.

## Requirements

Install all dependencies:

```
pip install -r requirements.txt
```

## How to Run

**1. Set up the database:**

```
python src/database.py
```

**2. Train the face recognition model:**

```
python src/train_model.py
```

**3. Generate sample attendance data:**

```
python src/sample_data.py
```

**4. Start the web dashboard:**

```
python src/app.py
```

Then open `http://127.0.0.1:5000` in a browser.

## Live Camera

To log attendance using the webcam:

```
python src/camera.py
```

## Testing

To run functional tests:

```
pytest src/test_functional.py
```

To run face recognition accuracy tests:

```
python src/test_model.py
```

## Dataset

The AT&T Database of Faces is required. Place it in `data/att_faces/` with folders named `s1` to `s40`.