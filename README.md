# Bowling Scoreboard Extractor

A Python + Streamlit computer-vision application that checks for the
presence of a bowling scoreboard in a calibrated region and extracts
scoreboard values using OpenCV and PaddleOCR.

## Features

- Upload a bowling scoreboard video.
- Verify scoreboard presence using the known scoreboard ROI and grid-line
  structure.
- Use the final video frame for the extraction stage.
- Read calibrated frame cells and TTL values with PaddleOCR.
- Display the extracted scoreboard as a structured table.
- Export the extracted scoreboard as JSON.

## Repository layout

```text
bowling-scoreboard-extractor/
├── README.md
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── config.toml
├── config/
│   └── final_scoreboard_cells.json
├── data/
│   └── .gitkeep
├── docs/
│   └── screenshots/
└── src/
    └── app.py
```

## Prerequisites

Use **Python 3.10.x**. The project was validated with Python 3.10.21.

Streamlit supports Python 3.10–3.14, but this project intentionally documents
Python 3.10 because the OpenCV/PaddleOCR pipeline was tested in that
environment. citeturn196894search0turn196894search2

## Setup on a new machine

### Windows PowerShell

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd bowling-scoreboard-extractor

py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run the following once in an elevated
PowerShell window:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate the environment again.

### macOS / Linux

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd bowling-scoreboard-extractor

python3.10 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Streamlit documents `venv` + `pip` as the normal local setup and supports
Windows, macOS, and Linux. citeturn196894search0turn196894search7

## Input video

The assignment supplies the sample video separately.

Do **not** commit the video to GitHub.

Download the supplied `bowling_scoreboard.mp4` and place it in:

```text
data/bowling_scoreboard.mp4
```

The `.gitignore` intentionally keeps local video files out of the repository.

## Run the application

From the repository root:

```bash
streamlit run src/app.py
```

or:

```bash
python -m streamlit run src/app.py
```

Streamlit documents both forms for launching an application. citeturn196894search0

Open the local address shown by Streamlit, normally:

```text
http://localhost:8501
```

## Important project file

The final application uses:

```text
config/final_scoreboard_cells.json
```

This contains the calibrated scoreboard cell coordinates required by the
extraction pipeline.

## Generated output

Runtime/debug files are written locally under:

```text
outputs/
```

Those files are intentionally ignored by Git because they are generated
artifacts rather than source code.

## Assignment evidence

Keep only a small curated set of final screenshots in:

```text
docs/screenshots/
```

Recommended screenshots:

1. Input video / application with video loaded.
2. Code/project running.
3. Scoreboard detected.
4. Final extracted scoreboard.

The complete demo video and PDF documentation are submitted separately
according to the assignment instructions.

## Troubleshooting

### Verify the environment

```bash
python --version
python -c "import cv2; print('OpenCV:', cv2.__version__)"
python -c "import paddle; print('PaddlePaddle:', paddle.__version__)"
python -c "from paddleocr import PaddleOCR; print('PaddleOCR import: OK')"
```

### Reinstall dependencies

```bash
pip install --upgrade --force-reinstall -r requirements.txt
```

For a clean environment, delete `.venv` and recreate it rather than mixing
packages from another project.

## Reproducibility

The repository keeps the source code, calibrated cell configuration, dependency
list, and documentation assets required for another machine to reproduce the
application. Streamlit also uses `requirements.txt` to install application
dependencies in deployment environments. citeturn196894search4turn196894search9
