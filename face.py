import cv2
import numpy as np


MAX_IMAGE_SIZE = 5 * 1024 * 1024


def detect_faces(image_bytes):
    """
    Detect whether exactly one face is visible.
    This function does NOT verify a person's identity.
    """

    if not image_bytes:
        raise ValueError("No image provided.")

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise ValueError("Image size must be below 5 MB.")

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Invalid image file.")

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    cascade_path = (
        cv2.data.haarcascades
        + "haarcascade_frontalface_default.xml"
    )

    detector = cv2.CascadeClassifier(cascade_path)

    if detector.empty():
        raise RuntimeError("Face detector could not be loaded.")

    faces = detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60)
    )

    return faces


def check_face_image(image_bytes):
    """
    Basic face-presence check only.
    Never use this result as identity authentication.
    """

    faces = detect_faces(image_bytes)

    if len(faces) == 0:
        return {
            "success": False,
            "verified": False,
            "message": "No face detected. Try again."
        }

    if len(faces) > 1:
        return {
            "success": False,
            "verified": False,
            "message": "Multiple faces detected. Only one person should be visible."
        }

    return {
        "success": True,
        "verified": False,
        "message": "One face detected. Identity verification is still required."
    }