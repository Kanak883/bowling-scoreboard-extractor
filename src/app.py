"""Streamlit application UI."""

import json
import tempfile
from pathlib import Path

import cv2
import streamlit as st

from src.config import APP_TITLE, PLAYERS
from src.detection import run_detection_preview
from src.extraction import run_extraction
from src.rendering import render_scoreboard_table

# ============================================================

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .main-title {
        font-size: 30px;
        font-weight: 700;
        margin-bottom: 2px;
    }

    .subtitle {
        color: #666;
        font-size: 14px;
        margin-bottom: 22px;
    }

    .section-note {
        color: #666;
        font-size: 13px;
        margin-top: -8px;
        margin-bottom: 10px;
    }

    .status-box {
        padding: 10px 12px;
        border-radius: 6px;
        border: 1px solid #ddd;
        background: #f7f7f7;
        margin-top: 8px;
    }

    .success-box {
        border-color: #b7ddb9;
        background: #f1faf2;
        color: #176b1d;
    }

    .error-box {
        border-color: #efb4b4;
        background: #fff3f3;
        color: #a02020;
    }

    .detection-summary {
        display: flex;
        gap: 22px;
        flex-wrap: wrap;
        margin-top: 8px;
        color: #444;
        font-size: 13px;
    }

    .score-card {
        border: 1px solid #d9d9d9;
        border-radius: 8px;
        padding: 8px;
        background: #fff;
        overflow-x: auto;
    }

    .score-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
    }

    .score-table th {
        background: #f1f3f5;
        color: #222;
        border: 1px solid #d8d8d8;
        padding: 8px 6px;
        text-align: center;
    }

    .score-table td {
        background: #fff;
        border: 1px solid #d8d8d8;
        padding: 8px 6px;
        text-align: center;
        min-width: 70px;
    }

    .score-table td.player {
        background: #f7f7f7;
        font-weight: 700;
        min-width: 50px;
    }

    .score-table td.ttl {
        background: #f5f9ff;
        font-weight: 700;
    }

    .score-roll {
        font-size: 14px;
        font-weight: 700;
    }

    .score-cum {
        font-size: 11px;
        color: #666;
        margin-top: 2px;
    }

    .missing {
        color: #999;
    }

    .workflow {
        color: #555;
        font-size: 13px;
        padding: 10px 12px;
        background: #f7f7f7;
        border-left: 3px solid #4a90e2;
        border-radius: 3px;
        margin-bottom: 18px;
    }
    
    /* ============================================================
       FINAL SCOREBOARD TEXT VISIBILITY FIX
       Streamlit's theme can inject very light text colors into
       elements rendered through unsafe HTML. Force the complete
       scoreboard to use readable dark text.
       ============================================================ */

    .score-card,
    .score-card table,
    .score-table,
    .score-table thead,
    .score-table tbody,
    .score-table tr,
    .score-table th,
    .score-table td,
    .score-table td.player,
    .score-table td.ttl,
    .score-roll,
    .score-cum,
    .score-table .missing {
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
        text-shadow: none !important;
    }

    .score-table th {
        background: #f1f3f5 !important;
    }

    .score-table td {
        background: #ffffff !important;
    }

    .score-table td.player {
        background: #f7f7f7 !important;
    }

    .score-table td.ttl {
        background: #f5f9ff !important;
    }

    .score-table .score-roll {
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
        font-weight: 700 !important;
    }

    .score-table .score-cum {
        color: #555555 !important;
        -webkit-text-fill-color: #555555 !important;
    }

    .score-table .missing {
        color: #777777 !important;
        -webkit-text-fill-color: #777777 !important;
    }

    /* Technical-detail metrics: dark readable text. */
    [data-testid="stMetric"],
    [data-testid="stMetric"] * {
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
    }

    [data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid #d0d0d0 !important;
        border-radius: 6px !important;
        box-shadow: none !important;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {
        color: #444444 !important;
        -webkit-text-fill-color: #444444 !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] div {
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
    }

    /* JSON download button: white with black text. */
    .stDownloadButton > button,
    .stDownloadButton > button:hover,
    .stDownloadButton > button:focus,
    .stDownloadButton > button:active {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        background: #ffffff !important;
        border: 1px solid #777777 !important;
        box-shadow: none !important;
        transition: none !important;
    }

    /* Keep uploader label text black. */
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label p,
    [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        opacity: 1 !important;
    }

    /* Keep uploader itself white rather than looking like one giant
       dark button. */
    [data-testid="stFileUploaderDropzone"] {
        background: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #999999 !important;
        box-shadow: none !important;
    }

    /* Actual upload button. */
    [data-testid="stFileUploaderDropzone"] button,
    [data-testid="stFileUploaderDropzone"] button:hover,
    [data-testid="stFileUploaderDropzone"] button:focus,
    [data-testid="stFileUploaderDropzone"] button:active {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        background: #ffffff !important;
        border: 1px solid #777777 !important;
    }

</style>
    """,
    unsafe_allow_html=True,
)




st.markdown(
    '<div class="main-title">🎳 Bowling Scoreboard Extractor</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    'Detect the scoreboard, verify its presence, and extract '
    'the populated bowling scores from the video.'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="workflow">
    <b>Workflow:</b>
    Upload video → Verify scoreboard presence → Extract cells →
    PaddleOCR → Final scoreboard
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 1. INPUT
# ============================================================

st.subheader(
    "1. Input Video"
)

uploaded = st.file_uploader(
    "Choose a bowling video",
    type=[
        "mp4",
        "mov",
        "avi",
        "mkv",
    ],
)

if not uploaded:

    st.info(
        "Upload the bowling video to begin."
    )

else:

    st.success(
        f"Video loaded: {uploaded.name}"
    )

    with st.expander(
        "Preview original video"
    ):
        st.video(uploaded)

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=Path(
            uploaded.name
        ).suffix,
    ) as tmp:

        tmp.write(
            uploaded.getbuffer()
        )

        video_path = Path(
            tmp.name
        )

    # ========================================================
    # AUTOMATIC SCOREBOARD PRESENCE CHECK
    # ========================================================

    file_signature = (
        f"{uploaded.name}:"
        f"{uploaded.size}"
    )

    if st.session_state.get(
        "detection_signature"
    ) != file_signature:

        with st.spinner(
            "Checking the video for scoreboard presence..."
        ):
            try:

                detection_preview = (
                    run_detection_preview(
                        video_path,
                        sample_count=20,
                    )
                )

                st.session_state[
                    "detection_signature"
                ] = file_signature

                st.session_state[
                    "detection_preview"
                ] = detection_preview

                # A video is considered to contain the scoreboard
                # when at least one sampled frame passes the grid test.
                st.session_state[
                    "scoreboard_present"
                ] = (
                    detection_preview[
                        "frames_detected"
                    ] > 0
                )

                st.session_state.pop(
                    "extraction_result",
                    None,
                )

            except Exception as exc:

                st.session_state[
                    "detection_preview_error"
                ] = (
                    f"{type(exc).__name__}: {exc}"
                )

    detection_preview = (
        st.session_state.get(
            "detection_preview"
        )
    )


    # ========================================================
    # 2. SCOREBOARD PRESENCE
    # ========================================================

    st.subheader(
        "2. Scoreboard Detection"
    )

    st.markdown(
        '<div class="section-note">'
        'The scoreboard location is calibrated. '
        'OpenCV checks whether the expected grid structure '
        'is present inside that ROI.'
        '</div>',
        unsafe_allow_html=True,
    )

    if detection_preview is not None:

        detection_rate = (
            detection_preview[
                "detection_rate"
            ]
        )

        frames_detected = (
            detection_preview[
                "frames_detected"
            ]
        )

        frames_tested = (
            detection_preview[
                "frames_tested"
            ]
        )

        if frames_detected > 0:

            st.markdown(
                f"""
                <div class="status-box success-box">
                    <b>✓ Scoreboard present in video</b>
                    <div class="detection-summary">
                        <span>
                            Frames tested: {frames_tested}
                        </span>
                        <span>
                            Detected: {frames_detected}
                        </span>
                        <span>
                            Detection rate: {detection_rate:.0%}
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:

            st.markdown(
                f"""
                <div class="status-box error-box">
                    <b>✗ Scoreboard not detected</b><br>
                    The expected grid structure was not found in
                    any of the sampled frames.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.image(
            detection_preview[
                "gif_path"
            ],
            caption=(
                "Detection preview: "
                "green = scoreboard grid present, "
                "red = not detected"
            ),
            width="stretch",
        )

    elif "detection_preview_error" in st.session_state:

        st.markdown(
            f"""
            <div class="status-box error-box">
                <b>Detection check failed</b><br>
                {st.session_state["detection_preview_error"]}
            </div>
            """,
            unsafe_allow_html=True,
        )


    # ========================================================
    # 3. EXTRACTION
    # ========================================================

    st.subheader(
        "3. Scoreboard Extraction"
    )

    st.markdown(
        '<div class="section-note">'
        'Once the scoreboard is confirmed, run the existing '
        'final-frame cell extraction and PaddleOCR pipeline.'
        '</div>',
        unsafe_allow_html=True,
    )

    extraction_allowed = (
        st.session_state.get(
            "scoreboard_present",
            False,
        )
    )

    extract_clicked = st.button(
        "Extract Scoreboard",
        type="primary",
        disabled=not extraction_allowed,
    )

    if not extraction_allowed:

        st.caption(
            "Extraction is enabled after the scoreboard "
            "presence check succeeds."
        )

    if extract_clicked:

        progress = st.progress(
            0,
            text="Starting extraction...",
        )

        try:

            progress.progress(
                15,
                text="Opening final frame...",
            )

            progress.progress(
                35,
                text="Verifying scoreboard grid...",
            )

            def update_status(message):
                progress.progress(
                    60,
                    text=message,
                )

            (
                scoreboard,
                detection_image,
                detection_path,
            ) = run_extraction(
                video_path,
                status_callback=update_status,
            )

            progress.progress(
                85,
                text="Running PaddleOCR...",
            )

            progress.progress(
                100,
                text="Extraction complete.",
            )

            st.session_state[
                "extraction_result"
            ] = {
                "scoreboard": scoreboard,
                "detection_image": detection_image,
                "detection_path": detection_path,
            }

            st.success(
                "Scoreboard extracted successfully."
            )

        except Exception as exc:

            progress.empty()

            st.markdown(
                f"""
                <div class="status-box error-box">
                    <b>Extraction failed</b><br>
                    {type(exc).__name__}: {exc}
                </div>
                """,
                unsafe_allow_html=True,
            )


    # ========================================================
    # 4. FINAL RESULT
    # ========================================================

    if (
        "extraction_result"
        in st.session_state
    ):

        result = st.session_state[
            "extraction_result"
        ]

        scoreboard = result[
            "scoreboard"
        ]

        detection_image = result[
            "detection_image"
        ]

        st.subheader(
            "4. Extracted Scoreboard"
        )

        st.markdown(
            render_scoreboard_table(
                scoreboard
            ),
            unsafe_allow_html=True,
        )

        st.caption(
            'Each populated frame shows the roll/result above '
            'the cumulative score. "—" means that value is not '
            'visible in the final frame.'
        )

        st.subheader(
            "Technical Details"
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Source Frame",
                scoreboard["frame"],
            )

        with c2:
            st.metric(
                "Video FPS",
                f'{scoreboard["fps"]:.2f}',
            )

        with c3:
            st.metric(
                "OCR Engine",
                "PaddleOCR",
            )

        st.image(
            cv2.cvtColor(
                detection_image,
                cv2.COLOR_BGR2RGB,
            ),
            caption=(
                "Final scoreboard detection"
            ),
            width="stretch",
        )

        with st.expander(
            "View OCR details"
        ):
            st.json(
                scoreboard
            )

        st.download_button(
            "Download scoreboard JSON",
            data=json.dumps(
                scoreboard,
                indent=2,
            ).encode("utf-8"),
            file_name="scoreboard.json",
            mime="application/json",
        )


st.divider()

st.caption(
    "Computer vision: OpenCV  •  OCR: PaddleOCR"
)