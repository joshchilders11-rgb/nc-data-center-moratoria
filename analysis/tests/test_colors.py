"""Map colors as drawn must stay apart, for normal and color-blind vision (OKLab distance x 100)."""
import itertools
import re
from pathlib import Path

import build_layer as layer
import numpy as np

REPO = Path(__file__).resolve().parents[2]
# Machado et al. (2009), severity 1.0, applied to linear RGB
VISION = {
    "normal": np.eye(3),
    "protan": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    "deutan": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    "tritan": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}
LMS = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
LAB = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
ACTIVE = (layer.IN_EFFECT, layer.BANNED, layer.CONSIDERING, layer.ENDED_CAT)


def drawn(hex_color, opacity=1.0):
    rgb = np.array([int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return rgb * opacity + (1 - opacity)      # over white


def oklab(rgb, vision):
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return 100 * (LAB @ np.cbrt(LMS @ np.clip(VISION[vision] @ linear, 0, 1)))


def apart(a, b, vision):
    return np.linalg.norm(oklab(a, vision) - oklab(b, vision))


def test_drawn_colors_stay_distinct():
    s = {c: layer.style("county", c, False) for c in ACTIVE}
    fills = {c: drawn(v["fill"], v["fill-opacity"]) for c, v in s.items()}
    lines = {c: drawn(layer.style("municipal", c, False)["stroke"]) for c in ACTIVE if c != layer.BANNED}
    for group in (fills, lines):
        for a, b in itertools.combinations(group, 2):
            assert apart(group[a], group[b], "normal") >= 15, (a, b)
            for vision in ("protan", "deutan", "tritan"):
                assert apart(group[a], group[b], vision) >= 8, (a, b, vision)


def test_page_legend_matches_the_layer():
    page = (REPO / "index.html").read_text(encoding="utf-8")
    for c in ACTIVE:
        m = re.search(r'\["' + re.escape(c) + r'", "(#[0-9A-F]{6})"(?:, ([0-9.]+))?\]', page)
        s = layer.style("county", c, False)
        assert (m.group(1), float(m.group(2) or 0.45)) == (s["fill"], s["fill-opacity"]), c


def test_readme_badges_match_the_layer():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for c in ACTIVE:
        assert layer.COLORS[c].strip("#") in readme, c


def luminance(hex_color):
    rgb = drawn(hex_color)
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return float(linear @ [0.2126, 0.7152, 0.0722])


def test_popup_label_text_is_readable():
    page = (REPO / "index.html").read_text(encoding="utf-8")
    m = re.search(r"var DARK_TEXT = \[(.*?)\];", page)
    dark = re.findall(r'"([^"]+)"', m.group(1)) if m else []
    for c in ACTIVE:
        a, b = luminance("#1F2328" if c in dark else "#FFFFFF"), luminance(layer.COLORS[c])
        assert (max(a, b) + 0.05) / (min(a, b) + 0.05) >= 4.5, c


def test_page_declares_an_icon():
    assert '<link rel="icon"' in (REPO / "index.html").read_text(encoding="utf-8")
