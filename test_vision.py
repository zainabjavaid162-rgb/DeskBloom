import unittest
from monitor import measurements
from vision import Landmarks


class Models(unittest.TestCase):
    def sample(self):
        import cv2
        import matplotlib
        from pathlib import Path

        photo = Path(matplotlib.get_data_path()) / "sample_data/grace_hopper.jpg"
        return cv2.cvtColor(cv2.imread(str(photo)), cv2.COLOR_BGR2RGB)

    def test_image_and_no_person(self):
        import numpy as np

        image = self.sample()
        with Landmarks(video=False) as detector:
            p, f = detector.detect(image)
            self.assertIsNotNone(p)
            self.assertIsNotNone(f)
            result = measurements(p, f, image.shape[1], image.shape[0])
            self.assertIsNotNone(result)
            self.assertGreater(result[5], 0)
            self.assertGreater(result[6], 0)
            p, f = detector.detect(np.zeros_like(image))
            self.assertIsNone(measurements(p, f, image.shape[1], image.shape[0]))

    def test_camera_worker(self):
        import queue
        import threading
        from unittest.mock import patch
        import cv2
        from app import camera

        frame = cv2.cvtColor(self.sample(), cv2.COLOR_RGB2BGR)
        released = threading.Event()

        class SampleCamera:
            def isOpened(self):
                return True

            def read(self):
                return True, frame.copy()

            def release(self):
                released.set()

        stop = threading.Event()
        frames = queue.Queue(1)
        with patch("cv2.VideoCapture", return_value=SampleCamera()):
            worker = threading.Thread(target=camera, args=(stop, frames, 0), daemon=True)
            worker.start()
            try:
                item = frames.get(timeout=30)
                self.assertNotIsInstance(item, str)
                values, preview = item
                self.assertIsNotNone(values)
                self.assertGreater(values[5], 0)
                self.assertEqual(preview.width, 640)
            finally:
                stop.set()
                worker.join(10)
            self.assertFalse(worker.is_alive())
            self.assertTrue(released.is_set())

    def test_video_timestamps(self):
        image = self.sample()
        with Landmarks(video=True) as detector:
            p, f = detector.detect(image)
            self.assertIsNotNone(p)
            self.assertIsNotNone(f)
            first = detector.last_ms
            detector.detect(image)
            self.assertGreater(detector.last_ms, first)


if __name__ == "__main__":
    unittest.main()
