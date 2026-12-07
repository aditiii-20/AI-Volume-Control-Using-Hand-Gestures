"""Control system volume with hand gestures (MediaPipe + OpenCV + PyAutoGUI).

Pose: thumb and index out, other three fingers folded.
Pinch thumb and index together = lower volume, spread them apart = raise volume.
Open your whole hand to stop controlling. Press 'q' to quit.
"""
import argparse
import time

import cv2
import mediapipe as mp
import pyautogui

from gesture_math import (
    INDEX_TIP, THUMB_TIP, Smoother, is_control_pose, key_presses_needed,
    pinch_ratio, ratio_to_volume,
)

pyautogui.FAILSAFE = False  # we never move the mouse, only press media keys
pyautogui.PAUSE = 0


def calibrate_to_zero():
    """We cannot read the real system volume with PyAutoGUI, so start from a known 0."""
    pyautogui.press("volumedown", presses=50)
    return 0


def draw_ui(frame, level, active, fps):
    h, w = frame.shape[:2]
    x, top, bottom = 40, int(h * 0.2), int(h * 0.8)
    cv2.rectangle(frame, (x, top), (x + 30, bottom), (200, 200, 200), 2)
    fill = bottom - int((bottom - top) * level / 100)
    color = (0, 200, 0) if active else (120, 120, 120)
    cv2.rectangle(frame, (x, fill), (x + 30, bottom), color, cv2.FILLED)
    cv2.putText(frame, f"{level}%", (x - 5, bottom + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    status = "CONTROLLING" if active else "open hand: paused"
    cv2.putText(frame, status, (w - 260, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    cv2.putText(frame, f"FPS {fps:.0f}", (w - 120, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--camera", type=int, default=0, help="camera index (default 0)")
    parser.add_argument("--no-calibrate", action="store_true",
                        help="skip setting volume to 0 at start (on-screen level may not match)")
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit(f"Could not open camera {args.camera}")

    current = 0 if args.no_calibrate else calibrate_to_zero()
    smoother = Smoother(alpha=0.3)
    hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.7,
                                     min_tracking_confidence=0.6)
    drawer = mp.solutions.drawing_utils
    last = time.time()

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)  # mirror view feels natural
            result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            active = False

            if result.multi_hand_landmarks:
                hand = result.multi_hand_landmarks[0]
                h, w = frame.shape[:2]
                pts = [(lm.x * w, lm.y * h) for lm in hand.landmark]
                drawer.draw_landmarks(frame, hand, mp.solutions.hands.HAND_CONNECTIONS)

                if is_control_pose(pts):
                    active = True
                    target = ratio_to_volume(smoother.update(pinch_ratio(pts)))
                    key, count = key_presses_needed(current, target)
                    if key:
                        pyautogui.press(key, presses=count)
                        current += 2 * count if key == "volumeup" else -2 * count
                        current = max(0, min(100, current))
                    p1 = tuple(map(int, pts[THUMB_TIP]))
                    p2 = tuple(map(int, pts[INDEX_TIP]))
                    cv2.line(frame, p1, p2, (0, 200, 0), 3)

            now = time.time()
            fps = 1 / max(now - last, 1e-6)
            last = now
            draw_ui(frame, current, active, fps)
            cv2.imshow("Volume Control using AI", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        hands.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
