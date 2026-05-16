# AI Attendance System using Face Recognition

An AI-based attendance system that automatically detects and recognizes students using face recognition and marks attendance in a database.

---

## Features

- **Face Detection** using YOLOv8 (pretrained)
- **Face Recognition** using face_recognition library
- **Automatic Attendance** marking with date & time
- **SQLite Database** for storing student and attendance data
- **Unknown Person Detection** with alert and image saving
- **CSV Export** for attendance reports
- **Modern GUI** built with CustomTkinter

---

## Project Structure

```
AI Attendence System/
├── dataset/               # Face images organized by student name
│   ├── Ali/               # 20-50 images of Ali
│   ├── Ahmed/             # 20-50 images of Ahmed
│   └── ...
├── encodings/             # Saved face encodings (auto-generated)
├── database/              # SQLite database file (auto-generated)
├── unknown_faces/         # Saved unknown face images (auto-generated)
│
├── main.py                # Entry point - run this to start
├── database.py            # Backend: Database operations
├── face_encoder.py        # Backend: Face encoding logic
├── detector.py            # Backend: YOLO + Face Recognition
│
├── gui_main.py            # GUI: Main dashboard window
├── gui_register.py        # GUI: Student registration
├── gui_attendance.py      # GUI: Mark attendance from photo
├── gui_records.py         # GUI: View/export attendance records
│
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

### Backend vs GUI Separation

| Backend Files | GUI Files |
|---|---|
| `database.py` - All DB operations | `gui_main.py` - Main dashboard |
| `face_encoder.py` - Face encoding | `gui_register.py` - Registration form |
| `detector.py` - Detection & matching | `gui_attendance.py` - Mark attendance |
| | `gui_records.py` - View records |

Backend files contain **zero GUI code**. GUI files only call backend functions.

---

## Installation

### Prerequisites
- Python 3.8+
- CMake (required for dlib/face_recognition)
- Visual Studio Build Tools (Windows)

### Install Dependencies

```bash
pip install -r requirements.txt
```

> **Note**: The `face_recognition` library requires `dlib`, which needs CMake.
> Install CMake from: https://cmake.org/download/
> On Windows, you may also need Visual Studio Build Tools with C++ workload.

---

## How to Use

### 1. Run the Application
```bash
python main.py
```

### 2. Register Students
- Click **"Register Students"** on the dashboard
- Fill in student name, roll number, and department
- Browse and select a folder containing 20-50 face images of the student
- Click **"Register Student"**

### 3. Encode Faces
- After registering students, go back to the dashboard
- Click **"Encode Faces"** to generate face encodings from the dataset
- This must be done after adding new students

### 4. Mark Attendance
- Click **"Mark Attendance"** on the dashboard
- Select a photo (classroom photo, group photo, or individual photo)
- The system will detect and recognize faces automatically
- Click **"Mark Attendance"** to save to the database

### 5. View Records
- Click **"View Records"** on the dashboard
- Filter by date or view all records
- Export to CSV for reporting

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.x | Main Programming Language |
| OpenCV | Image Processing |
| YOLOv8 (Ultralytics) | Person Detection |
| face_recognition | Face Matching |
| SQLite | Database |
| CustomTkinter | Modern GUI |
| NumPy | Data Handling |
| Pillow | Image Display in GUI |

---

## Database Schema

### Students Table
| Field | Type |
|---|---|
| student_id | INTEGER (Primary Key) |
| name | TEXT |
| roll_number | TEXT (Unique) |
| department | TEXT |

### Attendance Table
| Field | Type |
|---|---|
| attendance_id | INTEGER (Primary Key) |
| student_id | INTEGER (Foreign Key) |
| date | DATE |
| time | TIME |
| status | TEXT |

---

## Workflow

1. **Collect** face images of students (20-50 per student)
2. **Register** students through the GUI
3. **Encode** faces to create recognition data
4. **Select Photo** for attendance marking
5. **YOLO detects** persons in the photo
6. **face_recognition matches** detected faces with known encodings
7. **Attendance is marked** in the SQLite database
8. **Unknown faces** are saved and flagged with alerts
