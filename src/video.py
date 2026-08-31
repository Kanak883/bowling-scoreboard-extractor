"""Video and calibrated image-region helpers."""
from pathlib import Path
import cv2

def read_last_frame(video_path: Path):
    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open video: {video_path}"
        )

    total = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    fps = float(
        cap.get(cv2.CAP_PROP_FPS)
    )

    if total <= 0:
        cap.release()
        raise RuntimeError(
            "Video contains no readable frames."
        )

    last_index = total - 1

    cap.set(
        cv2.CAP_PROP_POS_FRAMES,
        last_index,
    )

    success, frame = cap.read()
    cap.release()

    if not success:
        raise RuntimeError(
            "Could not read final video frame."
        )

    return frame, last_index, fps, total

def crop_region(frame, box):
    x = box["x"]
    y = box["y"]
    w = box["width"]
    h = box["height"]

    return frame[
        y:y + h,
        x:x + w
    ]
