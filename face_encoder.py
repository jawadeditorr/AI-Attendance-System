"""
face_encoder.py - Backend: Face encoding operations.
Encodes faces from the dataset folder and saves them as a pickle file.
No GUI code here - pure logic only.
"""

import os
import pickle
import face_recognition

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
ENCODINGS_DIR = os.path.join(BASE_DIR, "encodings")
ENCODINGS_FILE = os.path.join(ENCODINGS_DIR, "face_encodings.pkl")


def encode_all_faces():
    """
    Scan the dataset/ folder and encode all student faces.
    Each subfolder name = student name.
    Returns (total_encodings, total_students).
    """
    os.makedirs(ENCODINGS_DIR, exist_ok=True)
    os.makedirs(DATASET_DIR, exist_ok=True)

    known_encodings = []
    known_names = []
    skipped = 0

    # Each subfolder in dataset/ is a student
    for student_name in os.listdir(DATASET_DIR):
        student_dir = os.path.join(DATASET_DIR, student_name)
        if not os.path.isdir(student_dir):
            continue

        print(f"[INFO] Encoding faces for: {student_name}")

        for img_file in os.listdir(student_dir):
            img_path = os.path.join(student_dir, img_file)

            # Skip non-image files
            if not img_file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                continue

            try:
                image = face_recognition.load_image_file(img_path)
                encodings = face_recognition.face_encodings(image)

                if encodings:
                    # Take the first face found in each image
                    known_encodings.append(encodings[0])
                    known_names.append(student_name)
                else:
                    skipped += 1
                    print(f"  [WARNING] No face found in: {img_file}")
            except Exception as e:
                skipped += 1
                print(f"  [ERROR] Could not process {img_file}: {e}")

    # Save encodings to pickle file
    data = {
        "encodings": known_encodings,
        "names": known_names
    }
    with open(ENCODINGS_FILE, "wb") as f:
        pickle.dump(data, f)

    total_students = len(set(known_names))
    total_encodings = len(known_encodings)
    print(f"[INFO] Encoding complete: {total_encodings} faces from {total_students} students.")
    if skipped > 0:
        print(f"[WARNING] Skipped {skipped} images (no face detected or error).")

    return total_encodings, total_students


def load_encodings():
    """Load saved face encodings from pickle file."""
    if not os.path.exists(ENCODINGS_FILE):
        return {"encodings": [], "names": []}

    with open(ENCODINGS_FILE, "rb") as f:
        data = pickle.load(f)
    return data


def get_encoding_stats():
    """Get stats about current encodings."""
    data = load_encodings()
    total = len(data["encodings"])
    students = len(set(data["names"])) if data["names"] else 0
    return total, students
