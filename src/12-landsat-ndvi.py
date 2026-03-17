from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

from landsat_ndvi import compute_ndvi, read_red_nir, save_ndvi_geotiff

INPUT_DIR = Path(__file__).resolve().parent.parent / "images_geotiff"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"
NDVI_TIF_DIR = OUTPUT_DIR / "ndvi_geotiff"

RED_BAND_INDEX = 3
NIR_BAND_INDEX = 4

COLORMAP = "RdYlGn"
VMIN = -1.0
VMAX = 1.0
NDVI_THRESHOLD = 0.50
BINARY_CMAP = ListedColormap(["white", "green"])


def _save_figure(fig: plt.Figure, path: Path) -> None: # type: ignore
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(path), dpi=150, bbox_inches="tight")


def main() -> None:
    tif_files = sorted(INPUT_DIR.glob("*.tif"))
    if not tif_files:
        raise FileNotFoundError(f"Brak plików .tif w katalogu: {INPUT_DIR}")

    years = []
    ndvi_maps = {}

    for tif_path in tif_files:
        year = tif_path.stem[:4]
        red, nir, profile = read_red_nir(
            tif_path,
            red_band=RED_BAND_INDEX,
            nir_band=NIR_BAND_INDEX,
        )
        ndvi = compute_ndvi(red, nir)

        years.append(year)
        ndvi_maps[year] = ndvi

        out_tif = NDVI_TIF_DIR / f"NDVI_{year}.tif"
        save_ndvi_geotiff(out_tif, ndvi, profile)

    print(f"  NDVI wizualizacja: vmin={VMIN:.1f}, vmax={VMAX:.1f}")

    for year in years:
        ndvi = ndvi_maps[year]

        fig_single, ax_single = plt.subplots(figsize=(6, 6))
        im_single = ax_single.imshow(ndvi, cmap=COLORMAP, vmin=VMIN, vmax=VMAX)
        ax_single.set_title(f"NDVI {year}")
        ax_single.axis("off")
        fig_single.colorbar(im_single, ax=ax_single, fraction=0.046, pad=0.04)
        fig_single.tight_layout()
        _save_figure(fig_single, OUTPUT_DIR / f"NDVI_{year}.png")
        plt.close(fig_single)

        print(f"  Zapisano: NDVI_{year}.png oraz NDVI_{year}.tif")

    fig_compare, axes = plt.subplots(2, 2, figsize=(10, 10))
    fig_compare.suptitle(
        f"NDVI mapy (Landsat)  vmin={VMIN:.1f}, vmax={VMAX:.1f}",
        fontsize=14,
        fontweight="bold",
    )

    for ax, year in zip(axes.flatten(), years):
        im = ax.imshow(ndvi_maps[year], cmap=COLORMAP, vmin=VMIN, vmax=VMAX)
        ax.set_title(year)
        ax.axis("off")
        fig_compare.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    fig_compare.tight_layout()
    _save_figure(fig_compare, OUTPUT_DIR / "NDVI_porownanie.png")
    print("  Zapisano: NDVI_porownanie.png")

    fig_binary, axes_binary = plt.subplots(2, 2, figsize=(10, 10))
    fig_binary.suptitle(
        f"NDVI progowanie (roślinność: NDVI ≥ {NDVI_THRESHOLD})",
        fontsize=14,
        fontweight="bold",
    )

    vegetation_series: dict[str, float] = {}

    for ax, year in zip(axes_binary.flatten(), years):
        mask = ndvi_maps[year] >= NDVI_THRESHOLD
        vegetation_pct = 100.0 * mask.mean()
        vegetation_series[year] = vegetation_pct

        ax.imshow(mask.astype(int), cmap=BINARY_CMAP, vmin=0, vmax=1)
        ax.set_title(f"{year}  ({vegetation_pct:.1f}% roślinności)")
        ax.axis("off")

        fig_single_binary, ax_single_binary = plt.subplots(figsize=(6, 6))
        ax_single_binary.imshow(mask.astype(int), cmap=BINARY_CMAP, vmin=0, vmax=1)
        ax_single_binary.set_title(f"NDVI binarne {year} (próg={NDVI_THRESHOLD})")
        ax_single_binary.axis("off")
        fig_single_binary.tight_layout()
        _save_figure(fig_single_binary, OUTPUT_DIR / f"NDVI_binary_{year}.png")
        plt.close(fig_single_binary)

        print(f"  Zapisano: NDVI_binary_{year}.png")

    fig_binary.tight_layout()
    _save_figure(fig_binary, OUTPUT_DIR / "NDVI_binary_porownanie.png")
    print("  Zapisano: NDVI_binary_porownanie.png")

    years_sorted = sorted(vegetation_series.keys(), key=int)
    years_numeric = [int(year) for year in years_sorted]
    vegetation_values = [vegetation_series[year] for year in years_sorted]

    fig_trend, ax_trend = plt.subplots(figsize=(8, 5))
    ax_trend.plot(years_numeric, vegetation_values, marker="o", linewidth=2, color="green", label="NDVI")
    ax_trend.set_title("Zmiany zakresu roślinności (NDVI) w czasie")
    ax_trend.set_xlabel("Rok")
    ax_trend.set_ylabel("Udział roślinności (%)")
    ax_trend.set_ylim(0, 100)
    ax_trend.set_xticks(years_numeric)
    ax_trend.grid(True, alpha=0.3)
    ax_trend.legend()
    fig_trend.tight_layout()

    _save_figure(fig_trend, OUTPUT_DIR / "NDVI_trend.png")
    print("  Zapisano: NDVI_trend.png")

    plt.show()


if __name__ == "__main__":
    main()
