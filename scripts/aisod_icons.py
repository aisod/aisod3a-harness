#!/usr/bin/env python3
"""Render every app icon and logo image in the repo from the AISOD 3A masters.

AISOD 3A replaces upstream's art (the Nous girl, the Hermes figure) with its own
mark: an A built from three layers. The masters live in ``assets/aisod3a/`` and
come from the AISOD brand kit (``D:\\AISOD Brand\\_tools\\aisod3a-kit\\kit.mjs``).

This script overwrites the image files the builds already consume, at the size
each file has today, so no build config has to change. Upstream's
``scripts/generate_icons.py`` (girl art) is not used by AISOD 3A.

Usage (from the repo root, with the harness venv):
    python scripts/aisod_icons.py
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

from PIL import Image

try:
    import resvg_py
except ImportError:  # pragma: no cover
    sys.exit("resvg-py is missing: run with the AISOD 3A venv python")

ROOT = Path(__file__).resolve().parents[1]
MASTERS = ROOT / "assets" / "aisod3a"

# Which master each kind of file is drawn from.
TILE_DARK = "tile-dark.svg"      # night rounded tile with the gradient mark (the app icon)
TILE_LIGHT = "tile-light.svg"    # white rounded tile with the light-tone mark
TILE_SMALL = "tile-small-dark.svg"  # bigger mark share, for 16-48 px
MARK_DARK = "mark-on-dark.svg"   # mark alone, transparent, for dark surfaces
MARK_LIGHT = "mark-on-light.svg"  # mark alone, transparent, for light surfaces
MARK_WHITE = "mark-white.svg"

ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]
ICNS_SIZES = [16, 32, 64, 128, 256, 512, 1024]

_cache: dict[tuple[str, int], Image.Image] = {}


def render(master: str, size: int) -> Image.Image:
    if master == TILE_DARK and size <= 48:
        master = TILE_SMALL
    key = (master, size)
    if key not in _cache:
        png = resvg_py.svg_to_bytes(svg_path=str(MASTERS / master), width=size, height=size)
        _cache[key] = Image.open(io.BytesIO(bytes(png))).convert("RGBA")
    return _cache[key].copy()


def fit(master: str, w: int, h: int) -> Image.Image:
    """Square art centred on a transparent w x h canvas (for wide or tall targets)."""
    side = min(w, h)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.paste(render(master, side), ((w - side) // 2, (h - side) // 2))
    return canvas


def png_target(path: Path, master: str) -> None:
    with Image.open(path) as old:
        w, h = old.size
    fit(master, w, h).save(path, optimize=True)


def ico_target(path: Path, master: str, sizes=ICO_SIZES) -> None:
    big = render(master, 256)
    imgs = [render(master, s) for s in sizes]
    big.save(path, format="ICO", sizes=[(s, s) for s in sizes], append_images=imgs)


def icns_target(path: Path, master: str) -> None:
    big = render(master, 1024)
    big.save(path, format="ICNS", append_images=[render(master, s) for s in ICNS_SIZES[:-1]])


def main() -> int:
    d = ROOT / "apps" / "desktop"
    done: list[Path] = []

    def png(p: Path, master: str) -> None:
        if p.exists():
            png_target(p, master)
            done.append(p)

    # Desktop app (Electron): window/taskbar/installer icons.
    for name, master in [("icon", TILE_DARK), ("icon-dark", TILE_DARK)]:
        png(d / "assets" / f"{name}.png", master)
        ico_target(d / "assets" / f"{name}.ico", master)
        icns_target(d / "assets" / f"{name}.icns", master)
        done += [d / "assets" / f"{name}.ico", d / "assets" / f"{name}.icns"]
    png(d / "assets" / "icon-mac.png", TILE_DARK)
    icns_target(d / "packaging" / "dmg-volume.icns", TILE_DARK)
    # macOS 26 Icon Composer layers: the mark alone, the system draws the tile.
    png(d / "assets" / "icon.icon" / "Assets" / "art-light.png", MARK_LIGHT)
    png(d / "assets" / "icon.icon" / "Assets" / "art-dark.png", MARK_DARK)
    png(d / "assets" / "icon.icon" / "Assets" / "mono.png", MARK_WHITE)
    # Windows MSIX logos.
    for p in sorted((d / "assets" / "appx").glob("*.png")):
        n = p.name
        if "lightunplated" in n:
            png(p, MARK_LIGHT)
        elif "unplated" in n:
            png(p, MARK_DARK)
        else:
            png(p, TILE_DARK)
    # In-app images.
    png(d / "public" / "apple-touch-icon.png", TILE_DARK)
    png(d / "public" / "hermes.png", TILE_DARK)
    for name, master in [("aisod-3a.png", TILE_LIGHT), ("aisod-3a-dark.png", TILE_DARK)]:
        render(master, 256).save(d / "public" / name, optimize=True)
        done.append(d / "public" / name)

    # Bootstrap installer (Tauri).
    b = ROOT / "apps" / "bootstrap-installer"
    for p in sorted((b / "src-tauri" / "icons").glob("*.png")):
        png(p, TILE_DARK)
    for p in sorted((b / "src-tauri" / "icons" / "icon.icon" / "Assets").glob("*.png")) if (b / "src-tauri" / "icons" / "icon.icon").exists() else []:
        png(p, MARK_WHITE if p.name == "mono.png" else MARK_DARK if "dark" in p.name else MARK_LIGHT)
    if (b / "src-tauri" / "icons" / "icon.ico").exists():
        ico_target(b / "src-tauri" / "icons" / "icon.ico", TILE_DARK, [16, 32, 64, 128, 256])
        icns_target(b / "src-tauri" / "icons" / "icon.icns", TILE_DARK)
    if (b / "public").exists():
        render(TILE_LIGHT, 256).save(b / "public" / "aisod-3a.png", optimize=True)

    # Web dashboard and docs site.
    ico_target(ROOT / "web" / "public" / "favicon.ico", TILE_DARK, [16, 32, 48])
    w = ROOT / "website" / "static" / "img"
    png(w / "logo.png", MARK_LIGHT)
    png(w / "logo-dark.png", MARK_DARK)
    for n in ("favicon-16x16.png", "favicon-32x32.png", "apple-touch-icon.png", "nous-logo.png", "nous-logo-dark.png"):
        png(w / n, TILE_DARK)
    if w.exists():
        ico_target(w / "favicon.ico", TILE_DARK, [16, 32, 48])
        (w / "favicon.svg").write_text((MASTERS / TILE_DARK).read_text(encoding="utf-8"), encoding="utf-8")

    print(f"AISOD 3A icons: wrote {len(done)} files from {MASTERS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
