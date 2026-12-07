# Volume Control using AI

Control your computer's volume with hand gestures in front of a webcam. No mouse, no keyboard.

Built with **Python, OpenCV, MediaPipe Hands and PyAutoGUI**.

## How it works

1. **OpenCV** reads frames from the webcam.
2. **MediaPipe Hands** finds 21 landmarks on your hand in each frame.
3. The distance between the **thumb tip** and **index tip** is divided by the palm size (wrist to middle knuckle). Because of this, the gesture works the same whether your hand is near the camera or far away.
4. That ratio is smoothed (moving average) and mapped to a 0–100 volume level.
5. **PyAutoGUI** presses the system `volumeup` / `volumedown` media keys until the volume reaches that level. Each press changes the volume by 2% on Windows.

## Gestures

| Gesture | Effect |
|---|---|
| Thumb + index out, other 3 fingers folded | Control mode: pinch to lower, spread to raise |
| Open hand (all fingers out) | Paused: volume stays where it is |
| Press `q` | Quit |

The "fold three fingers" pose is required so that waving your hand in front of the camera doesn't change the volume by accident.

## Setup

Python 3.9–3.12 is needed (MediaPipe doesn't support newer versions yet).

```bash
git clone https://github.com/aditiii-20/AI-Volume-Control-Using-Hand-Gestures.git
cd AI-Volume-Control-Using-Hand-Gestures
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python volume_control.py
```

At startup the program sets the system volume to 0. PyAutoGUI can press volume keys but can't read the current volume, so starting from a known level keeps the on-screen bar accurate. Use `--no-calibrate` to skip this, and `--camera 1` to pick a different webcam.

## Tests

The gesture maths lives in `gesture_math.py` with no camera dependencies, so it can be tested on its own:

```bash
python -m unittest -v
```

## Project structure

```
volume_control.py       camera loop, MediaPipe detection, on-screen UI, key presses
gesture_math.py         pinch ratio, volume mapping, control pose, smoothing
test_gesture_math.py    unit tests for the maths
```

## Limitations and ideas

- Media-key volume control works on Windows and most Linux desktops. On macOS, PyAutoGUI volume keys may need extra permissions.
- The program tracks volume itself after calibration. If you change the volume another way while it runs, the bar will be off until you restart.
- Ideas: mute with a fist, use `pycaw` on Windows to read and set the exact volume, add left/right-hand support.
