"""
detector.py - Backend: YOLO detection + Face Recognition matching.
Uses YOLOv8 for person detection and face_recognition for face matching.
No GUI code here - pure logic only.
"""

import os
import cv2
import numpy as np
import face_recognition
from ultralytics import YOLO
from datetime import datetime

from face_encoder import load_encodings
from database import get_student_by_name, mark_attendance

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UNKNOWN_DIR = os.path.join(BASE_DIR, "unknown_faces")
os.makedirs(UNKNOWN_DIR, exist_ok=True)

# Load YOLOv8 pretrained model (downloads automatically on first run)
yolo_model = None


def get_yolo_model():
    """Lazy-load the YOLO model."""
    global yolo_model
    if yolo_model is None:
        yolo_model = YOLO("yolov8n.pt")
    return yolo_model


def detect_and_recognize(image_path, tolerance=0.5):
    """
    Detect persons using YOLO, then recognize faces using face_recognition.

    Args:
        image_path: Path to the image file.
        tolerance: Face matching tolerance (lower = stricter).

    Returns:
        recognized: List of (name, bounding_box, confidence)
        annotated_image: Image with drawn bounding boxes
    """
    # Load known encodings
    data = load_encodings()
    known_encodings = data["encodings"]
    known_names = data["names"]

    # Read image
    image = cv2.imread(image_path)
    if image is None:
        print("[ERROR] Could not read image.")
        return [], None

    # Ensure the array is contiguous for dlib
    rgb_image = np.ascontiguousarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    model = get_yolo_model()

    # YOLO detection - detect persons (class 0 in COCO)
    results = model(image, verbose=False)

    recognized = []
    unknown_count = 0

    for result in results:
        boxes = result.boxes
        for box in boxes:
            cls = int(box.cls[0])
            if cls != 0:  # Only "person" class
                continue

            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # Extract person region from the RGB image and ensure contiguous
            person_roi = np.ascontiguousarray(rgb_image[y1:y2, x1:x2])
            if person_roi.size == 0:
                continue

            # Find faces within the person region
            face_locations = face_recognition.face_locations(person_roi)
            face_encs = face_recognition.face_encodings(person_roi, face_locations)

            for face_enc, face_loc in zip(face_encs, face_locations):
                name = "Unknown"

                if known_encodings:
                    matches = face_recognition.compare_faces(
                        known_encodings, face_enc, tolerance=tolerance
                    )
                    face_distances = face_recognition.face_distance(
                        known_encodings, face_enc
                    )

                    if True in matches:
                        best_idx = np.argmin(face_distances)
                        if matches[best_idx]:
                            name = known_names[best_idx]

                # Adjust face coordinates to full image
                top, right, bottom, left = face_loc
                face_bbox = (x1 + left, y1 + top, x1 + right, y1 + bottom)

                if name == "Unknown":
                    unknown_count += 1
                    _save_unknown_face(image, y1 + top, y1 + bottom, x1 + left, x1 + right, unknown_count)

                recognized.append((name, face_bbox, conf))

    # Fallback: If YOLO found no persons, try direct face detection
    if not recognized:
        face_locations = face_recognition.face_locations(rgb_image)
        face_encs = face_recognition.face_encodings(rgb_image, face_locations)

        for face_enc, face_loc in zip(face_encs, face_locations):
            name = "Unknown"

            if known_encodings:
                matches = face_recognition.compare_faces(
                    known_encodings, face_enc, tolerance=tolerance
                )
                face_distances = face_recognition.face_distance(
                    known_encodings, face_enc
                )

                if True in matches:
                    best_idx = np.argmin(face_distances)
                    if matches[best_idx]:
                        name = known_names[best_idx]

            top, right, bottom, left = face_loc
            face_bbox = (left, top, right, bottom)

            if name == "Unknown":
                unknown_count += 1
                _save_unknown_face(image, top, bottom, left, right, unknown_count)

            recognized.append((name, face_bbox, 1.0))

    # Draw results on image
    annotated = draw_results(image, recognized)
    return recognized, annotated


def draw_results(image, recognized):
    """Draw bounding boxes and names on the image."""
    annotated = image.copy()
    for name, bbox, conf in recognized:
        x1, y1, x2, y2 = bbox
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
        label = f"{name}"
        cv2.putText(annotated, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    return annotated


def _save_unknown_face(image, top, bottom, left, right, count):
    """Save a cropped unknown face image."""
    try:
        face_crop = image[top:bottom, left:right]
        if face_crop.size > 0:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(UNKNOWN_DIR, f"unknown_{timestamp}_{count}.jpg")
            cv2.imwrite(path, face_crop)
    except Exception as e:
        print(f"[WARNING] Could not save unknown face: {e}")


def mark_attendance_for_recognized(recognized_faces):
    """
    Mark attendance for all recognized (non-unknown) faces.

    Returns:
        List of (name, status_message)
    """
    results = []
    for name, bbox, conf in recognized_faces:
        if name != "Unknown":
            student = get_student_by_name(name)
            if student:
                success = mark_attendance(student[0])  # student_id
                if success:
                    results.append((name, "✅ Attendance Marked"))
                else:
                    results.append((name, "⚠️ Already Marked Today"))
            else:
                results.append((name, "❌ Not in Database"))
        else:
            results.append(("Unknown", "🚨 Unknown Person Detected"))
    return results
