import logging
import threading
import time
from dataclasses import dataclass

import numpy as np

from config import settings

logger = logging.getLogger("uvicorn.error")  # uvicorn's own logger, so the lines reach journalctl

_detector = None
_on_gpu = False
_switch_lock = threading.Lock()
_GPU_MAX_SECONDS = 0.3

_INDEX_MCP = 5
_PINKY_MCP = 17


@dataclass
class HandMarker:
    knuckle_width_px: float
    index_x: float
    index_y: float
    pinky_x: float
    pinky_y: float


def _create_detector(use_gpu: bool):
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision

    delegate = python.BaseOptions.Delegate.GPU if use_gpu else python.BaseOptions.Delegate.CPU
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=settings.hand_landmarker_path, delegate=delegate),
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.7,
    )
    return vision.HandLandmarker.create_from_options(options)


def _run(detector, on_gpu: bool, image_bgr: np.ndarray):
    import cv2
    import mediapipe as mp

    # The GPU path needs four channels.
    if on_gpu:
        image = mp.Image(image_format=mp.ImageFormat.SRGBA, data=cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGBA))
    else:
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB))
    return detector.detect(image)


def _create_gpu_detector():
    """A GPU detector that has proved it works, or an exception."""
    detector = _create_detector(use_gpu=True)
    blank = np.zeros((720, 1280, 3), dtype=np.uint8)
    _run(detector, True, blank)  # the first run also compiles the shaders
    started = time.perf_counter()
    _run(detector, True, blank)
    elapsed = time.perf_counter() - started
    # Without a usable GPU, OpenGL can silently render in software, far slower than the CPU path.
    if elapsed > _GPU_MAX_SECONDS:
        raise RuntimeError(f"GPU test run took {elapsed * 1000:.0f} ms, probably software rendering")
    return detector


def load_model():
    global _detector, _on_gpu
    if settings.hand_landmarker_gpu:
        try:
            _detector, _on_gpu = _create_gpu_detector(), True
            logger.info("Hand landmarker running on GPU")
            return
        except Exception as exc:
            logger.warning("Hand landmarker GPU start failed, using CPU: %s", exc)
    try:
        _detector, _on_gpu = _create_detector(use_gpu=False), False
        logger.info("Hand landmarker running on CPU")
    except Exception as exc:
        # The detection endpoint will be unavailable for photos without a sticker.
        logger.error("Hand landmarker not available: %s", exc)


def _switch_to_cpu():
    global _detector, _on_gpu
    with _switch_lock:
        if _on_gpu:  # another request may have switched already
            _detector, _on_gpu = _create_detector(use_gpu=False), False


def _detect(image_bgr: np.ndarray):
    detector, on_gpu = _detector, _on_gpu
    try:
        return _run(detector, on_gpu, image_bgr)
    except Exception as exc:
        if not on_gpu:
            raise
        logger.warning("Hand landmarker GPU run failed, switching to CPU: %s", exc)
    _switch_to_cpu()
    return _run(_detector, _on_gpu, image_bgr)


def detect_knuckle_width(image_bgr: np.ndarray) -> HandMarker | None:
    if _detector is None:
        raise RuntimeError("MediaPipe not available.")

    result = _detect(image_bgr)

    if not result.hand_landmarks:
        return None

    landmarks = result.hand_landmarks[0]
    h, w = image_bgr.shape[:2]

    index_x = landmarks[_INDEX_MCP].x * w
    index_y = landmarks[_INDEX_MCP].y * h
    pinky_x = landmarks[_PINKY_MCP].x * w
    pinky_y = landmarks[_PINKY_MCP].y * h

    knuckle_width_px = float(np.sqrt((index_x - pinky_x) ** 2 + (index_y - pinky_y) ** 2))

    return HandMarker(
        knuckle_width_px=knuckle_width_px,
        index_x=index_x,
        index_y=index_y,
        pinky_x=pinky_x,
        pinky_y=pinky_y,
    )
