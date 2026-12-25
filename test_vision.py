import unittest
from monitor import measurements


class Models(unittest.TestCase):
    def test_sample(self):
        import cv2, mediapipe as mp, matplotlib
        from pathlib import Path

        photo = Path(matplotlib.get_data_path()) / "sample_data/grace_hopper.jpg"
        image = cv2.cvtColor(cv2.imread(str(photo)), cv2.COLOR_BGR2RGB)
        with (
            mp.solutions.pose.Pose(static_image_mode=True) as pose,
            mp.solutions.face_mesh.FaceMesh(static_image_mode=True) as mesh,
        ):
            p = pose.process(image).pose_landmarks
            f = mesh.process(image).multi_face_landmarks
            result = measurements(
                p.landmark, f[0].landmark, image.shape[1], image.shape[0]
            )
            self.assertIsNotNone(result)
            self.assertGreater(result[5], 0)
            self.assertGreater(result[6], 0)
