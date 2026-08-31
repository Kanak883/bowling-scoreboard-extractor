"""Project configuration and paths."""

from pathlib import Path

APP_TITLE = "Bowling Scoreboard Extractor"

SCOREBOARD_ROI = {
    "x": 43,
    "y": 29,
    "width": 1850,
    "height": 780,
}

VISIBILITY_THRESHOLD = 20

CALIBRATED_REFERENCE_FRAME = 1734

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CELL_CONFIG = (
    PROJECT_ROOT
    / "config"
    / "final_scoreboard_cells.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "inspection"
    / "final_extraction_ui"
)

PLAYERS = {
    "J": 5,
    "V": 5,
    "P": 4,
    "T": 4,
}
