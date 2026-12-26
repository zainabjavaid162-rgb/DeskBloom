"""Local MediaPipe Tasks inference, with versioned official model downloads."""

from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import tempfile
import time
from urllib.request import urlopen

MODELS = Path(__file__).resolve().parent / "models"
MODEL_BASE = "https://storage.googleapis.com/mediapipe-models/"
MODEL_FILES = {
    "pose_landmarker_lite.task": (
        "pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task",
        "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a",
    ),
    "face_landmarker.task": (
        "face_landmarker/face_landmarker/float16/1/face_landmarker.task",
        "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff",
    ),
}


def ensure_model(name):
    url, expected = MODEL_FILES[name]
    MODELS.mkdir(parents=True, exist_ok=True)
    target = MODELS / name
    if target.is_file() and sha256(target.read_bytes()).hexdigest() == expected:
        return target
    try:
        with urlopen(MODEL_BASE + url, timeout=30) as response:
            data = response.read(32 * 1024 * 1024 + 1)
        if sha256(data).hexdigest() != expected:
            raise ValueError("Model checksum mismatch")
        # Atomic replacement avoids leaving a partial file after interruption.
        with tempfile.NamedTemporaryFile(dir=MODELS, delete=False) as f:
            temp = Path(f.name)
            f.write(data)
        try:
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    except (OSError, ValueError) as exc:
        raise RuntimeError(
            f"Could not prepare {name}. Check internet access for the first camera run and retry."
        ) from exc
    return target


class Landmarks:
    """Context-managed pair of detectors. Video timestamps must increase."""

    def __init__(self, video=True):
        self.video = video
        self.stack = ExitStack()
        self.last_ms = -1

    def __enter__(self):
        import mediapipe as mp

        self.mp = mp
        api = mp.tasks.vision
        mode = api.RunningMode.VIDEO if self.video else api.RunningMode.IMAGE
        try:
            self.pose = self.stack.enter_context(api.PoseLandmarker.create_from_options(
                api.PoseLandmarkerOptions(
                    base_options=mp.tasks.BaseOptions(
                        model_asset_path=str(ensure_model("pose_landmarker_lite.task"))),
                    running_mode=mode, num_poses=1,
                )))
            self.face = self.stack.enter_context(api.FaceLandmarker.create_from_options(
                api.FaceLandmarkerOptions(
                    base_options=mp.tasks.BaseOptions(
                        model_asset_path=str(ensure_model("face_landmarker.task"))),
                    running_mode=mode, num_faces=1,
                )))
        except BaseException:
            self.stack.close()
            raise
        return self

    def detect(self, rgb):
        import numpy as np

        image = self.mp.Image(
            image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)
        )
        if self.video:
            now = max(self.last_ms + 1, time.monotonic_ns() // 1_000_000)
            self.last_ms = now
            p = self.pose.detect_for_video(image, now).pose_landmarks
            f = self.face.detect_for_video(image, now).face_landmarks
        else:
            p = self.pose.detect(image).pose_landmarks
            f = self.face.detect(image).face_landmarks
        return p[0] if p else None, f[0] if f else None

    def __exit__(self, *args):
        return self.stack.__exit__(*args)


if __name__ == "__main__":
    for name in MODEL_FILES:
        print("Ready:", ensure_model(name).name)
