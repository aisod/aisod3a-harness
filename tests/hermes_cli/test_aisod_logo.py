"""AISOD 3A shows its own mark, not upstream's art (see assets/aisod3a and scripts/aisod_icons.py)."""

from pathlib import Path

from hermes_cli import aisod_brand

ROOT = Path(__file__).resolve().parents[2]


def test_masters_exist():
    for name in ("mark-on-dark.svg", "mark-on-light.svg", "mark-white.svg", "tile-dark.svg", "tile-light.svg"):
        assert (ROOT / "assets" / "aisod3a" / name).is_file(), name


def test_brand_mark_images_exist_and_upstream_art_is_gone():
    pub = ROOT / "apps" / "desktop" / "public"
    assert (pub / "aisod-3a.png").is_file() and (pub / "aisod-3a-dark.png").is_file()
    for gone in ("nous-girl.png", "nous-girl-dark.png", "hermes-sprite.png", "hermes-frames"):
        assert not (pub / gone).exists(), gone
    src = (ROOT / "apps" / "desktop" / "src" / "components" / "brand-mark.tsx").read_text(encoding="utf-8")
    assert "aisod-3a" in src and "nous-girl" not in src


def test_banner_hero_is_the_layered_a():
    hero = aisod_brand.BANNER_HERO
    assert "Hermes" not in hero and "Nous" not in hero
    assert "▄██▄" in hero and "#4FE3DC" in hero


def test_window_title_is_aisod():
    html = (ROOT / "apps" / "desktop" / "index.html").read_text(encoding="utf-8")
    assert "<title>AISOD 3A</title>" in html
