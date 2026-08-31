"""Final scoreboard extraction pipeline."""

import json
import cv2

from src.config import (
    CELL_CONFIG,
    OUTPUT_DIR,
    PLAYERS,
    SCOREBOARD_ROI,
    VISIBILITY_THRESHOLD,
)
from src.detection import (
    count_vertical_lines,
    make_detection_visualization,
)
from src.ocr import (
    extract_frame_cell,
    extract_ttl,
    get_ocr,
)
from src.video import (
    crop_region,
    read_last_frame,
)


def run_extraction(
    video_path,
    status_callback=None,
):
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with CELL_CONFIG.open(
        "r",
        encoding="utf-8",
    ) as f:
        config = json.load(f)

    frame, frame_index, fps, total = (
        read_last_frame(
            video_path
        )
    )

    def status(message):
        if status_callback:
            status_callback(message)

    status(
        "Checking scoreboard..."
    )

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

    detection_image = (
        make_detection_visualization(
            frame,
            SCOREBOARD_ROI,
            line_count,
            lines,
        )
    )

    detection_path = (
        OUTPUT_DIR
        / "scoreboard_detection.png"
    )

    cv2.imwrite(
        str(detection_path),
        detection_image,
    )

    if not detected:
        raise RuntimeError(
            "Scoreboard was not detected "
            f"(only {line_count} vertical "
            f"lines; threshold is "
            f"{VISIBILITY_THRESHOLD})."
        )

    status(
        "Scoreboard detected."
    )

    ocr = get_ocr()

    scoreboard = {
        "frame": frame_index,
        "fps": fps,
        "total_frames": total,
        "players": {},
    }

    total_fields = sum(
        count + 1
        for count in PLAYERS.values()
    )

    processed = 0

    for player, frame_count in PLAYERS.items():

        scoreboard["players"][player] = {
            "frames": {},
            "ttl": None,
        }

        for frame_number in range(
            1,
            frame_count + 1,
        ):

            field = (
                f"{player}_F{frame_number}"
            )

            if field not in config["fields"]:
                continue

            processed += 1

            status(
                f"Reading {field}..."
            )

            crop = crop_region(
                frame,
                config["fields"][field],
            )

            roll, cumulative = (
                extract_frame_cell(
                    ocr,
                    crop,
                    field,
                )
            )

            scoreboard[
                "players"
            ][player][
                "frames"
            ][str(frame_number)] = {
                "roll": (
                    roll["text"]
                    if roll
                    else None
                ),
                "roll_confidence": (
                    roll["confidence"]
                    if roll
                    else None
                ),
                "cumulative": (
                    cumulative["value"]
                    if cumulative
                    else None
                ),
                "cumulative_confidence": (
                    cumulative[
                        "confidence"
                    ]
                    if cumulative
                    else None
                ),
            }

        ttl_field = (
            f"{player}_TTL"
        )

        if ttl_field in config["fields"]:

            processed += 1

            status(
                f"Reading {ttl_field}..."
            )

            crop = crop_region(
                frame,
                config["fields"][
                    ttl_field
                ],
            )

            ttl = extract_ttl(
                ocr,
                crop,
                ttl_field,
            )

            scoreboard[
                "players"
            ][player][
                "ttl"
            ] = ttl

    json_path = (
        OUTPUT_DIR
        / "scoreboard_ui.json"
    )

    with json_path.open(
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            scoreboard,
            f,
            indent=2,
        )

    return (
        scoreboard,
        detection_image,
        detection_path,
    )
