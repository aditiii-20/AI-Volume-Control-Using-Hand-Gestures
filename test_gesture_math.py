import unittest

from gesture_math import (
    Smoother, is_control_pose, key_presses_needed, pinch_ratio, ratio_to_volume,
)


def hand(thumb, index, folded=True):
    """Build 21 fake landmarks: wrist at (0, 100), middle knuckle at (0, 0) -> palm size 100."""
    pts = [(0.0, 50.0)] * 21  # filler for the landmarks the tests do not use
    pts[0] = (0.0, 100.0)   # wrist
    pts[9] = (0.0, 0.0)     # middle knuckle
    pts[4] = thumb
    pts[8] = index
    for tip, pip in ((12, 10), (16, 14), (20, 18)):
        pts[pip] = (0.0, 20.0)
        pts[tip] = (0.0, 40.0) if folded else (0.0, -30.0)
    return pts


class GestureMathTests(unittest.TestCase):
    def test_pinch_ratio_is_scale_independent(self):
        near = hand((0, 0), (60, 0))
        far = [(x / 2, y / 2) for x, y in near]
        self.assertAlmostEqual(pinch_ratio(near), 0.6)
        self.assertAlmostEqual(pinch_ratio(far), 0.6)

    def test_ratio_to_volume_clamps(self):
        self.assertEqual(ratio_to_volume(0.0), 0)
        self.assertEqual(ratio_to_volume(5.0), 100)
        self.assertEqual(ratio_to_volume((0.25 + 1.6) / 2), 50)

    def test_control_pose(self):
        self.assertTrue(is_control_pose(hand((0, 0), (50, 0), folded=True)))
        self.assertFalse(is_control_pose(hand((0, 0), (50, 0), folded=False)))

    def test_key_presses(self):
        self.assertEqual(key_presses_needed(0, 50), ("volumeup", 25))
        self.assertEqual(key_presses_needed(50, 41), ("volumedown", 4))
        self.assertEqual(key_presses_needed(50, 51), (None, 0))

    def test_smoother(self):
        s = Smoother(alpha=0.5)
        self.assertEqual(s.update(10), 10)
        self.assertEqual(s.update(20), 15)


if __name__ == "__main__":
    unittest.main()
