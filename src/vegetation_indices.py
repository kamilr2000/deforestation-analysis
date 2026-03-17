from pathlib import Path

import cv2
import numpy as np

def load_rgb_channels(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    raw = np.fromfile(str(path), dtype=np.uint8)
    bgr = cv2.imdecode(raw, cv2.IMREAD_COLOR)

    if bgr is None:
        raise FileNotFoundError(f"Nie można wczytać obrazu: {path}")

    bgr_f32 = bgr.astype(np.float32) / 255.0
    b, g, r = bgr_f32[:, :, 0], bgr_f32[:, :, 1], bgr_f32[:, :, 2]
    return r, g, b


def load_bgr(path: Path) -> np.ndarray:
    raw = np.fromfile(str(path), dtype=np.uint8)
    bgr = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(f"Nie można wczytać obrazu: {path}")
    return bgr


def equalize_histogram_hsv(bgr: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    hsv[:, :, 2] = cv2.equalizeHist(hsv[:, :, 2])
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

# Index formulas

def compute_vari(r: np.ndarray, g: np.ndarray, b: np.ndarray) -> np.ndarray:
    numerator = g - r
    denominator = g + r - b
    return np.where(denominator != 0.0, numerator / denominator, 0.0).astype(np.float32)


def compute_gli(r: np.ndarray, g: np.ndarray, b: np.ndarray) -> np.ndarray:
    numerator = 2.0 * g - r - b
    denominator = 2.0 * g + r + b
    return np.where(denominator != 0.0, numerator / denominator, 0.0).astype(np.float32)


def compute_vigreen(r: np.ndarray, g: np.ndarray, b: np.ndarray) -> np.ndarray:
    numerator = g - r
    denominator = g + r
    return np.where(denominator != 0.0, numerator / denominator, 0.0).astype(np.float32)
