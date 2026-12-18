import os
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_DIR = os.path.join(BASE_DIR, "face_data")

os.makedirs(FACE_DIR, exist_ok=True)

CASCADE_PATH = (
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

detector = cv2.CascadeClassifier(CASCADE_PATH)


def extract_face(image_bytes):
    try:
        image_array = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:
            return None

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        faces = detector.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(80, 80)
        )

        if len(faces) != 1:
            return None

        x, y, w, h = faces[0]
        face = gray[y:y+h, x:x+w]

        return cv2.resize(face, (150, 150))

    except Exception:
        return None


def save_face(user_id, image_bytes):
    face = extract_face(image_bytes)

    if face is None:
        return False

    path = os.path.join(FACE_DIR, f"{user_id}.png")

    return bool(cv2.imwrite(path, face))


def verify_face(user_id, image_bytes):
    face = extract_face(image_bytes)

    if face is None:
        return False

    path = os.path.join(FACE_DIR, f"{user_id}.png")

    if not os.path.exists(path):
        return False

    registered = cv2.imread(path, cv2.IMREAD_GRAYSCALE)

    if registered is None:
        return False

    registered = cv2.resize(registered, (150, 150))

    difference = cv2.absdiff(registered, face)
    score = float(np.mean(difference))

    # Demo-only image similarity check.
    return score < 35