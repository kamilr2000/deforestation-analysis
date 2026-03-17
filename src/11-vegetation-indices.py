"""
Vegetation index analysis for RGB images (1985 – 2011).

Computes VARI, GLI, and VIGREEN for each image in the `images/` folder
and produces:
  - One comparison figure per index (4 years side by side) saved to `output/`
  - One per-year per-index PNG saved to `output/`

Usage
-----
    python src/11-vegetation-indices.py
"""

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from vegetation_indices import (
    compute_gli,
    compute_vari,
    compute_vigreen,
    equalize_histogram_hsv,
    load_bgr,
    load_rgb_channels,
)

# Config

IMAGES_DIR = Path(__file__).resolve().parent.parent / "images"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"

IMAGE_FILES = sorted(IMAGES_DIR.glob("*.png"))

INDICES = {
    "VARI": compute_vari,
    "GLI": compute_gli,
    "VIGREEN": compute_vigreen,
}

COLORMAP = "RdYlGn"
PERCENTILE_LOW = 2
PERCENTILE_HIGH = 98


# Thresholding parameters
THRESHOLDS = {
    "VARI":    0.04,   # range approx. [-0.06,  0.23]
    "GLI":     0.07,   # range approx. [ 0.02,  0.15]
    "VIGREEN": 0.04,   # range approx. [-0.03,  0.13]
}

def _year_label(path: Path) -> str:
    return path.stem


def _save_figure(fig: plt.Figure, path: Path) -> None: # type: ignore
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(path), dpi=150, bbox_inches="tight")


def _empirical_range(maps: list) -> tuple[float, float]:
    pooled = np.concatenate([m.ravel() for m in maps])
    vmin = float(np.percentile(pooled, PERCENTILE_LOW))
    vmax = float(np.percentile(pooled, PERCENTILE_HIGH))
    return vmin, vmax


def _threshold_mask(index_map: np.ndarray, threshold: float) -> np.ndarray:
    """Return a boolean mask: True where index_map >= threshold (vegetation)."""
    return index_map >= threshold

def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not IMAGE_FILES:
        raise FileNotFoundError(f"Brak plików PNG w katalogu: {IMAGES_DIR}")

    results: dict[str, dict[str, object]] = {}
    bgr_images: dict[str, object] = {}
    for img_path in IMAGE_FILES:
        year = _year_label(img_path)
        r, g, b = load_rgb_channels(img_path)
        bgr_images[year] = load_bgr(img_path)
        results[year] = {
            "VARI": compute_vari(r, g, b),
            "GLI": compute_gli(r, g, b),
            "VIGREEN": compute_vigreen(r, g, b),
        }
        print(f"  Wczytano i obliczono indeksy dla: {img_path.name}")

    years = list(results.keys())

    index_ranges: dict[str, tuple[float, float]] = {}
    for index_name in INDICES:
        all_maps = [results[year][index_name] for year in years]
        vmin, vmax = _empirical_range(all_maps)
        index_ranges[index_name] = (vmin, vmax)
        print(f"  {index_name}: vmin={vmin:.4f}, vmax={vmax:.4f}")

    fig_rgb, axes_rgb = plt.subplots(2, 2, figsize=(10, 10))
    fig_rgb.suptitle("Kompozycja RGB (oryginalne obrazy)", fontsize=15, fontweight="bold")
    for ax, year in zip(axes_rgb.flatten(), years):
        bgr = bgr_images[year]
        ax.imshow(bgr[:, :, ::-1])   # type: ignore
        ax.set_title(year, fontsize=13)
        ax.axis("off")
    fig_rgb.tight_layout()
    _save_figure(fig_rgb, OUTPUT_DIR / "RGB_oryginalne.png")
    print("  Zapisano: RGB_oryginalne.png")

    fig_eq, axes_eq = plt.subplots(2, 2, figsize=(10, 10))
    fig_eq.suptitle("Kompozycja RGB po wyrównaniu histogramu (HSV)", fontsize=15, fontweight="bold")
    for ax, year in zip(axes_eq.flatten(), years):
        bgr_eq = equalize_histogram_hsv(bgr_images[year]) # type: ignore
        ax.imshow(bgr_eq[:, :, ::-1])  # BGR → RGB
        ax.set_title(year, fontsize=13)
        ax.axis("off")
    fig_eq.tight_layout()
    _save_figure(fig_eq, OUTPUT_DIR / "RGB_wyrownanie_histogramu.png")
    print("  Zapisano: RGB_wyrownanie_histogramu.png")

    for index_name in INDICES:
        vmin, vmax = index_ranges[index_name]
        fig, axes = plt.subplots(2, 2, figsize=(10, 10))
        fig.suptitle(
            f"{index_name}  (vmin={vmin:.3f}, vmax={vmax:.3f})",
            fontsize=14, fontweight="bold",
        )

        for ax, year in zip(axes.flatten(), years):
            index_map = results[year][index_name]
            im = ax.imshow(index_map, cmap=COLORMAP, vmin=vmin, vmax=vmax)
            ax.set_title(year, fontsize=13)
            ax.axis("off")
            fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

        fig.tight_layout()
        comparison_path = OUTPUT_DIR / f"{index_name}_porownanie.png"
        _save_figure(fig, comparison_path)
        print(f"  Zapisano: {comparison_path.name}")

    forest_area_series: dict[str, dict[str, float]] = {index_name: {} for index_name in THRESHOLDS}
    for index_name, threshold in THRESHOLDS.items():
        vegetation_pcts = []
        fig, axes = plt.subplots(2, 2, figsize=(10, 10))
        fig.suptitle(
            f"{index_name} – progowanie (próg ≥ {threshold})",
            fontsize=14, fontweight="bold",
        )

        for ax, year in zip(axes.flatten(), years):
            mask = _threshold_mask(results[year][index_name], threshold) # type: ignore
            pct = 100.0 * mask.mean()
            vegetation_pcts.append((year, pct))
            forest_area_series[index_name][year] = pct
            ax.imshow(mask, cmap="Greens", vmin=0, vmax=1)
            ax.set_title(f"{year}  ({pct:.1f}% roślinności)", fontsize=12)
            ax.axis("off")

        fig.tight_layout()
        threshold_path = OUTPUT_DIR / f"{index_name}_progowanie.png"
        _save_figure(fig, threshold_path)
        print(f"  Zapisano: {threshold_path.name}")
        for year, pct in vegetation_pcts:
            print(f"    {year}: {pct:.1f}% pikseli >= {threshold}")

    years_sorted = sorted(years, key=int)
    years_numeric = [int(year) for year in years_sorted]

    fig_trend, ax_trend = plt.subplots(figsize=(8, 5))
    for index_name in THRESHOLDS:
        y_values = [forest_area_series[index_name][year] for year in years_sorted]
        ax_trend.plot(years_numeric, y_values, marker="o", linewidth=2, label=index_name)

    ax_trend.set_title("Percentage of Forest Area Over Time")
    ax_trend.set_xlabel("Year")
    ax_trend.set_ylabel("Percentage of Forest Area (%)")
    ax_trend.set_ylim(0, 100)
    ax_trend.set_xticks(years_numeric)
    ax_trend.grid(True, alpha=0.3)
    ax_trend.legend()
    fig_trend.tight_layout()

    trend_path = OUTPUT_DIR / "wylesianie_trend.png"
    _save_figure(fig_trend, trend_path)
    print(f"  Zapisano: {trend_path.name}")

    for year, index_maps in results.items():
        for index_name, index_map in index_maps.items():
            vmin, vmax = index_ranges[index_name]
            fig, ax = plt.subplots(figsize=(5, 5))
            im = ax.imshow(index_map, cmap=COLORMAP, vmin=vmin, vmax=vmax)  # type: ignore
            ax.set_title(f"{index_name} – {year}", fontsize=13)
            ax.axis("off")
            fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
            fig.tight_layout()

            out_path = OUTPUT_DIR / f"{index_name}_{year}.png"
            _save_figure(fig, out_path)
            plt.close(fig)

    print(f"\nWszystkie wyniki zapisane w: {OUTPUT_DIR}")

    plt.show()


if __name__ == "__main__":
    main()
