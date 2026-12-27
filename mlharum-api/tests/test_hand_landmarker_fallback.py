"""The hand landmarker uses the GPU when it works and the CPU otherwise."""
from types import SimpleNamespace

import numpy as np
import pytest

from services import mediapipe_service as svc

IMAGE = np.zeros((100, 200, 3), dtype=np.uint8)


def _hand_result():
    points = [SimpleNamespace(x=0.0, y=0.0) for _ in range(21)]
    points[17] = SimpleNamespace(x=0.5, y=0.0)
    return SimpleNamespace(hand_landmarks=[points])


@pytest.fixture
def fake(monkeypatch):
    """Detectors are just "gpu"/"cpu"; failures are switched on per test."""
    state = SimpleNamespace(gpu_starts=True, gpu_runs=True, created=[])

    def create(use_gpu):
        state.created.append("gpu" if use_gpu else "cpu")
        if use_gpu and not state.gpu_starts:
            raise RuntimeError("no EGL display")
        return state.created[-1]

    def run(detector, on_gpu, image):
        assert detector == ("gpu" if on_gpu else "cpu")
        if on_gpu and not state.gpu_runs:
            raise RuntimeError("GPU lost")
        return _hand_result()

    monkeypatch.setattr(svc, "_create_detector", create)
    monkeypatch.setattr(svc, "_run", run)
    monkeypatch.setattr(svc, "_detector", None)
    monkeypatch.setattr(svc, "_on_gpu", False)
    monkeypatch.setattr(svc.settings, "hand_landmarker_gpu", True)
    return state


def test_uses_gpu_when_it_works(fake):
    svc.load_model()
    assert svc._on_gpu and fake.created == ["gpu"]


def test_falls_back_when_gpu_does_not_start(fake):
    fake.gpu_starts = False
    svc.load_model()
    assert not svc._on_gpu
    assert svc.detect_knuckle_width(IMAGE).knuckle_width_px == pytest.approx(100)


def test_falls_back_when_gpu_is_too_slow(fake, monkeypatch):
    monkeypatch.setattr(svc, "_GPU_MAX_SECONDS", -1)
    svc.load_model()
    assert not svc._on_gpu


def test_setting_forces_cpu(fake, monkeypatch):
    monkeypatch.setattr(svc.settings, "hand_landmarker_gpu", False)
    svc.load_model()
    assert fake.created == ["cpu"]


def test_gpu_failure_during_a_scan_still_answers(fake):
    svc.load_model()
    fake.gpu_runs = False
    assert svc.detect_knuckle_width(IMAGE).knuckle_width_px == pytest.approx(100)
    svc.detect_knuckle_width(IMAGE)
    assert not svc._on_gpu and fake.created == ["gpu", "cpu"]
