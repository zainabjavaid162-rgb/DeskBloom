import unittest
from monitor import Monitor


class Checks(unittest.TestCase):
    def setUp(self):
        self.m = Monitor()
        self.m.base = self.frame = (200, 240, 0.5, 0, 0, 0.28, 0.15, None)

    def run_frames(self, seconds, frame):
        for _ in range(seconds * 10):
            result = self.m.step(frame, 0.1, 30, 5)
        return result

    def test_break(self):
        self.assertTrue(self.run_frames(31, self.frame)[3])
        self.run_frames(2, None)
        self.assertAlmostEqual(self.m.streak, 31)
        self.run_frames(4, None)
        self.assertEqual(self.m.streak, 0)
        self.assertEqual(self.m.breaks, 1)
        self.assertAlmostEqual(self.m.total, 31)

    def test_position(self):
        self.assertEqual(
            self.run_frames(2, self.frame[:-1] + (1,))[0], "Likely standing"
        )
        self.assertEqual(self.m.total, 0)
        self.assertTrue(self.run_frames(16, (200, 240, 0.3, 0, 0, 0.28, 0.15, None))[3])

    def test_blink(self):
        eyes = self.frame[:5] + (0.04, 0.15, None)
        self.assertFalse(self.m.step(eyes, 0.15, 30, 5)[3])
        self.run_frames(1, self.frame)
        self.assertTrue(self.run_frames(2, eyes)[3])

    def test_snooze(self):
        self.m.snooze = 35
        self.assertFalse(self.run_frames(31, self.frame)[3])
        self.assertTrue(self.run_frames(5, self.frame)[3])

    def test_unset(self):
        self.m.base = None
        self.run_frames(5, self.frame)
        self.assertEqual(self.m.total, 0)

    def test_long_gap(self):
        self.m.step(self.frame, 600, 30, 5)
        self.assertEqual(self.m.total, 0)


if __name__ == "__main__":
    unittest.main()
