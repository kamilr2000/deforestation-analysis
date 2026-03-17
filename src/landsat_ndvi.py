from pathlib import Path

import numpy as np
import rasterio


def read_red_nir(path: Path, red_band: int = 3, nir_band: int = 4) -> tuple[np.ndarray, np.ndarray, dict]:
    with rasterio.open(path) as src:
        red = src.read(red_band).astype(np.float32)
        nir = src.read(nir_band).astype(np.float32)
        profile = src.profile.copy()
    return red, nir, profile


def compute_ndvi(red: np.ndarray, nir: np.ndarray) -> np.ndarray:
    numerator = nir - red
    denominator = nir + red
    ndvi = np.where(denominator != 0.0, numerator / denominator, 0.0)
    return ndvi.astype(np.float32)


def save_ndvi_geotiff(path: Path, ndvi: np.ndarray, profile: dict) -> None:
    out_profile = profile.copy()
    out_profile.update(count=1, dtype="float32", nodata=None)

    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, "w", **out_profile) as dst:
        dst.write(ndvi, 1)
