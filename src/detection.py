"""Scoreboard presence detection and visualization."""
from pathlib import Path
import cv2

from PIL import Image

from src.config import OUTPUT_DIR, SCOREBOARD_ROI, VISIBILITY_THRESHOLD
from src.video import crop_region

def count_vertical_lines(image):
    """
    Assignment-specific scoreboard visibility heuristic.

    The scoreboard has many vertical structural lines.
    Count prominent near-vertical line segments inside
    the calibrated scoreboard ROI.
    """
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    edges = cv2.Canny(
        gray,
        50,
        150,
    )

    lines = cv2.HoughLinesP(
        edges,
        1,
        3.141592653589793 / 180,
        threshold=50,
        minLineLength=max(
            30,
            image.shape[0] // 12,
        ),
        maxLineGap=8,
    )

    if lines is None:
        return 0, []

    vertical = []

    for line in lines[:, 0]:
        x1, y1, x2, y2 = map(int, line)

        dx = x2 - x1
        dy = y2 - y1

        if abs(dy) <= 0:
            continue

        angle_ok = abs(dx) <= max(
            3,
            int(abs(dy) * 0.12),
        )

        if angle_ok:
            vertical.append(
                (x1, y1, x2, y2)
            )

    return len(vertical), vertical

def make_detection_visualization(
    frame,
    roi,
    line_count,
    lines,
):
    debug = frame.copy()

    x = roi["x"]
    y = roi["y"]
    w = roi["width"]
    h = roi["height"]

    # Scoreboard ROI.
    cv2.rectangle(
        debug,
        (x, y),
        (x + w, y + h),
        (0, 255, 0),
        3,
    )

    # Show detected vertical lines inside ROI.
    for x1, y1, x2, y2 in lines:
        cv2.line(
            debug,
            (x + x1, y + y1),
            (x + x2, y + y2),
            (255, 0, 0),
            1,
        )

    status = (
        "SCOREBOARD DETECTED"
        if line_count >= VISIBILITY_THRESHOLD
        else "SCOREBOARD NOT DETECTED"
    )

    color = (
        (0, 180, 0)
        if line_count >= VISIBILITY_THRESHOLD
        else (0, 0, 255)
    )

    cv2.rectangle(
        debug,
        (40, 40),
        (650, 105),
        (255, 255, 255),
        -1,
    )

    cv2.putText(
        debug,
        status,
        (55, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.85,
        color,
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        debug,
        f"Vertical grid lines: {line_count}",
        (55, 95),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (30, 30, 30),
        1,
        cv2.LINE_AA,
    )

    return debug

def run_detection_preview(
    video_path,
    sample_count=20,
):
    """
    Test whether the calibrated scoreboard region contains the
    expected grid structure across the video.

    This is intentionally a presence detector, not a locator:
    the scoreboard coordinates are already calibrated.
    """
    cap = cv2.VideoCapture(
        str(video_path)
    )

    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open video: {video_path}"
        )

    total_frames = int(
        cap.get(
            cv2.CAP_PROP_FRAME_COUNT
        )
    )

    fps = float(
        cap.get(
            cv2.CAP_PROP_FPS
        )
    )

    if total_frames <= 0:
        cap.release()
        raise RuntimeError(
            "Video contains no readable frames."
        )

    # Include the first and last frames and evenly sample
    # the middle of the video.
    sample_indices = sorted(
        set(
            int(round(i))
            for i in __import__("numpy").linspace(
                0,
                total_frames - 1,
                min(
                    sample_count,
                    total_frames,
                ),
            )
        )
    )

    preview_frames = []
    detected_count = 0
    observations = []

    for frame_index in sample_indices:

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            frame_index,
        )

        success, frame = cap.read()

        if not success:
            continue

        roi_crop = crop_region(
            frame,
            SCOREBOARD_ROI,
        )

        line_count, lines = (
            count_vertical_lines(
                roi_crop
            )
        )

        detected = (
            line_count >= VISIBILITY_THRESHOLD
        )

        if detected:
            detected_count += 1

        # Red means the expected scoreboard grid is not
        # sufficiently visible; green means it is present.
        box_color = (
            (0, 200, 0)
            if detected
            else (0, 0, 255)
        )

        debug = frame.copy()

        x = SCOREBOARD_ROI["x"]
        y = SCOREBOARD_ROI["y"]
        w = SCOREBOARD_ROI["width"]
        h = SCOREBOARD_ROI["height"]

        cv2.rectangle(
            debug,
            (x, y),
            (x + w, y + h),
            box_color,
            4,
        )

        # Draw detected vertical grid lines.
        for x1, y1, x2, y2 in lines:
            cv2.line(
                debug,
                (x + x1, y + y1),
                (x + x2, y + y2),
                box_color,
                1,
            )

        label = (
            "SCOREBOARD PRESENT"
            if detected
            else "SCOREBOARD NOT DETECTED"
        )

        # Compact label panel.
        panel_w = 620
        panel_h = 76

        cv2.rectangle(
            debug,
            (25, 25),
            (25 + panel_w, 25 + panel_h),
            (255, 255, 255),
            -1,
        )

        cv2.rectangle(
            debug,
            (25, 25),
            (25 + panel_w, 25 + panel_h),
            box_color,
            2,
        )

        cv2.putText(
            debug,
            label,
            (42, 56),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            box_color,
            2,
            cv2.LINE_AA,
        )

        cv2.putText(
            debug,
            f"Frame {frame_index}  |  Grid lines: {line_count}",
            (42, 83),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (35, 35, 35),
            1,
            cv2.LINE_AA,
        )

        # Scale down only for the preview GIF, preserving
        # the actual full-resolution frame for extraction.
        preview_width = 720

        if debug.shape[1] > preview_width:
            scale = (
                preview_width
                / debug.shape[1]
            )

            preview_h = int(
                debug.shape[0]
                * scale
            )

            debug = cv2.resize(
                debug,
                (
                    preview_width,
                    preview_h,
                ),
                interpolation=cv2.INTER_AREA,
            )

        preview_frames.append(
            cv2.cvtColor(
                debug,
                cv2.COLOR_BGR2RGB,
            )
        )

        observations.append(
            {
                "frame": frame_index,
                "grid_lines": line_count,
                "detected": detected,
            }
        )

    cap.release()

    if not preview_frames:
        raise RuntimeError(
            "Could not read any sampled frames."
        )

    gif_path = (
        OUTPUT_DIR
        / "scoreboard_detection_preview.gif"
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    pil_frames = [
        Image.fromarray(frame)
        for frame in preview_frames
    ]

    pil_frames[0].save(
        gif_path,
        format="GIF",
        save_all=True,
        append_images=pil_frames[1:],
        duration=350,
        loop=0,
    )

    return {
        "gif_path": gif_path,
        "frames_tested": len(observations),
        "frames_detected": detected_count,
        "detection_rate": (
            detected_count
            / len(observations)
        ),
        "observations": observations,
        "fps": fps,
        "total_frames": total_frames,
    }
