import cv2
import time
import requests
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MOBIUS_URL = "http://10.0.20.215:7579/Mobius/SRC-Test/gesture_control"
headers = {
    "Accept": "application/json",
    "X-M2M-RI": "12345",
    "X-M2M-origin": "SSRC-Test",
    "Content-Type": "application/vnd.onem2m-res+json; ty=4"
}
TARGET_GESTURES = {"Open_Palm", "Closed_Fist", "Victory", "Thumb_Up"}
HOLD_SECONDS = 2.0

base_options = python.BaseOptions(model_asset_path="gesture_recognizer.task")
options = vision.GestureRecognizerOptions(
    base_options=base_options,
    num_hands=1,
    min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.3,
    min_tracking_confidence=0.3
)
recognizer = vision.GestureRecognizer.create_from_options(options)

cap = cv2.VideoCapture(0)
current_gesture = None
start_time = 0
sent_flag = False

def send_to_mobius(gesture_name, score):
    payload = {"m2m:cin": {"con": f"{gesture_name},{score:.2f}"}}
    try:
        res = requests.post(MOBIUS_URL, json=payload, headers=headers, timeout=2)
        print(f"[MOBIUS SENT] {gesture_name} ({score:.2f}) -> {res.status_code}")
    except Exception as e:
        print(f"[MOBIUS ERROR] {e}")

while True:
    ret, frame = cap.read()
    if not ret:
        continue
    mp_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=mp_rgb)
    result = recognizer.recognize(mp_image)

    detected = "None"
    score = 0.0
    if result.gestures and len(result.gestures[0]) > 0:
        top = result.gestures[0][0]
        if top.category_name in TARGET_GESTURES and top.score >= 0.4:
            detected = top.category_name
            score = top.score

    if detected != "None":
        if detected == current_gesture:
            elapsed = time.time() - start_time
            cv2.putText(frame, f"{detected} ({elapsed:.1f}s / 2.0s)", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            if elapsed >= HOLD_SECONDS and not sent_flag:
                send_to_mobius(detected, score)
                sent_flag = True
        else:
            current_gesture = detected
            start_time = time.time()
            sent_flag = False
    else:
        current_gesture = None
        sent_flag = False
        cv2.putText(frame, "Waiting for gesture...", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 200, 200), 2)

    cv2.imshow("MediaPipe Gesture Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
