"""Pure gesture math, kept free of OpenCV/MediaPipe so it can be unit tested."""
import math

# MediaPipe Hands landmark indices
WRIST = 0
THUMB_TIP = 4
INDEX_TIP = 8
INDEX_PIP = 6
MIDDLE_TIP = 12
MIDDLE_PIP = 10
RING_TIP = 16
RING_PIP = 14
PINKY_TIP = 20
PINKY_PIP = 18
MIDDLE_MCP = 9


def distance(a, b):
    """Euclidean distance between two (x, y) points."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pinch_ratio(landmarks):
    """Thumb-index distance divided by palm size (wrist to middle knuckle).

    Dividing by palm size makes the gesture work the same whether the hand
    is close to the camera or far away.
    """
    palm = distance(landmarks[WRIST], landmarks[MIDDLE_MCP])
    if palm == 0:
        return 0.0
    return distance(landmarks[THUMB_TIP], landmarks[INDEX_TIP]) / palm


def ratio_to_volume(ratio, low=0.25, high=1.6):
    """Map a pinch ratio to a 0-100 volume level, clamped at both ends."""
    if high <= low:
        raise ValueError("high must be greater than low")
    level = (ratio - low) / (high - low) * 100
    return int(round(min(100, max(0, level))))


def finger_is_up(landmarks, tip, pip):
    """In image coordinates y grows downwards, so an extended finger has tip above pip."""
    return landmarks[tip][1] < landmarks[pip][1]


def is_control_pose(landmarks):
    """Control pose: middle, ring and pinky all folded (only thumb + index out).

    Volume only changes while this pose is held, so normal hand movement in
    front of the camera does not change the volume by accident.
    """
    folded = [
        not finger_is_up(landmarks, MIDDLE_TIP, MIDDLE_PIP),
        not finger_is_up(landmarks, RING_TIP, RING_PIP),
        not finger_is_up(landmarks, PINKY_TIP, PINKY_PIP),
    ]
    return all(folded)


class Smoother:
    """Exponential moving average to stop the volume jittering frame to frame."""

    def __init__(self, alpha=0.3):
        if not 0 < alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")
        self.alpha = alpha
        self.value = None

    def update(self, x):
        self.value = x if self.value is None else self.alpha * x + (1 - self.alpha) * self.value
        return self.value


def key_presses_needed(current, target, step=2):
    """How many volume key presses move `current` to `target`.

    Windows changes volume by 2% per media-key press. Returns (key, count)
    where key is 'volumeup', 'volumedown' or None.
    """
    diff = target - current
    count = int(abs(diff) // step)
    if count == 0:
        return None, 0
    return ("volumeup" if diff > 0 else "volumedown"), count
