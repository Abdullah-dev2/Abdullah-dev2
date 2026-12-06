"""Extract variable-width horizontal engraved SVG vector ribbons from a studio portrait.

Uses pure Pillow + NumPy computer-vision preprocessing:
1. Calibrated foreground person silhouette segmentation (eliminating background clutter).
2. Gentle horizontal illumination balancing + foreground percentile tone stretch.
3. Difference-of-Gaussians (DoG) ridge extraction to preserve glasses rims, eyes, and smile.
4. Horizontal scanline ribbon vectorization outputting compact SVG path strings for both
   light mode (dark ink on warm stone paper) and dark mode (luminous woodcut on obsidian).

Usage:
    python scripts/extract_portrait.py [path/to/portrait.jpg]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

DEFAULT_PORTRAIT = Path(r"d:\Github\Abdullah-dev2.github.io\public\portrait.jpg")
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "data" / "portrait_paths.json"


def segment_subject(im: Image.Image) -> np.ndarray:
    """Estimate a smooth, halo-free person cutout matte for the portrait headshot."""
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    head_d = ((xn - 0.502) / 0.132) ** 2 + ((yn - 0.285) / 0.196) ** 2
    head_core = (head_d <= 0.80).astype(np.float32)
    head_outer = (head_d <= 1.06).astype(np.float32)

    is_skin = (r > b + 0.055) & (r > g - 0.005) & (lum > 0.20) & (lum < 0.84)
    is_dark_hair = (lum < 0.22) & (yn < 0.34) & (head_d < 1.08)
    is_glasses = (lum < 0.18) & (yn > 0.22) & (yn < 0.38) & (np.abs(xn - 0.502) < 0.145)
    is_navy = (b >= r + 0.005) & (lum < 0.34) & (yn > 0.43)
    is_shirt = (lum > 0.56) & (np.abs(r - b) < 0.11) & (yn > 0.43) & (yn < 0.72) & (np.abs(xn - 0.50) < 0.145)
    is_tie = (r > g + 0.05) & (lum < 0.46) & (yn > 0.49) & (np.abs(xn - 0.56) < 0.125)

    neck_zone = (yn >= 0.42) & (yn <= 0.57) & (xn >= 0.385) & (xn <= 0.612)
    neck_m = np.where(neck_zone & (is_skin | is_shirt | is_navy | is_tie | (np.abs(xn - 0.50) < 0.09)), 1.0, 0.0)

    left_edge = np.where(
        yn < 0.67,
        0.388 - 0.245 * np.clip((yn - 0.455) / 0.215, 0, 1) ** 0.78,
        0.143 - 0.045 * np.clip((yn - 0.67) / 0.33, 0, 1),
    )
    right_edge = np.where(
        yn < 0.67,
        0.602 + 0.184 * np.clip((yn - 0.455) / 0.215, 0, 1) ** 0.78,
        0.786 + 0.072 * np.clip((yn - 0.67) / 0.33, 0, 1),
    )
    torso_core = ((yn >= 0.475) & (xn >= left_edge + 0.025) & (xn <= right_edge - 0.025)).astype(np.float32)
    torso_rim = ((yn >= 0.455) & (xn >= left_edge) & (xn <= right_edge)).astype(np.float32)

    is_bg = ((g > r + 0.02) & (g > b + 0.015)) | ((lum > 0.50) & (~is_skin) & (~is_shirt))
    rim_head = np.where(head_outer > 0, np.where(is_skin | is_dark_hair | is_glasses, 1.0, 0.0), 0.0)
    rim_torso = np.where(torso_rim > 0, np.where((is_navy | is_shirt | is_tie) & (~is_bg), 1.0, 0.0), 0.0)

    raw = np.maximum.reduce([head_core, neck_m, torso_core, rim_head, rim_torso])
    m_im = Image.fromarray((np.clip(raw, 0, 1) * 255).astype(np.uint8), "L")
    m_im = m_im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    m_im = m_im.filter(ImageFilter.GaussianBlur(radius=2.5))
    return np.asarray(m_im, dtype=np.float32) / 255.0


def build_tone_and_ridges(im: Image.Image, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute illumination-balanced tone map, DoG edge ridges, and feathered bottom alpha."""
    w, h = im.size
    box = (int(w * 0.17), int(h * 0.05), int(w * 0.83), int(h * 0.80))
    crop = im.crop(box)
    cmask = Image.fromarray((mask * 255).astype(np.uint8), "L").crop(box)

    gray = ImageOps.grayscale(crop)
    smooth = gray.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(radius=0.7))
    arr = np.asarray(smooth, dtype=np.float32)
    alpha = np.asarray(cmask, dtype=np.float32) / 255.0

    ch, cw = arr.shape
    x_lin = np.linspace(1.0, 0.0, cw, dtype=np.float32)[None, :]
    y_face = np.clip(1.0 - np.abs(np.linspace(0, 1, ch, dtype=np.float32)[:, None] - 0.34) / 0.24, 0.0, 1.0)
    balanced = np.clip(arr + 24.0 * x_lin * y_face * alpha, 0, 255)

    fg_vals = balanced[alpha > 0.5]
    lo, hi = np.percentile(fg_vals, [2, 93])
    tone = np.power(np.clip((balanced - lo) / max(1.0, hi - lo), 0.0, 1.0), 0.72)

    fine = np.asarray(gray.filter(ImageFilter.GaussianBlur(radius=1.2)), dtype=np.float32)
    coarse = np.asarray(gray.filter(ImageFilter.GaussianBlur(radius=5.0)), dtype=np.float32)
    ridges = np.clip((coarse - fine) / 30.0, 0.0, 1.0)

    y_grad = np.linspace(0.0, 1.0, ch, dtype=np.float32)[:, None]
    bottom_fade = np.clip((1.0 - y_grad) / 0.16, 0.0, 1.0)
    return tone, ridges, alpha * bottom_fade


def vectorize_cyanotype(
    tone: np.ndarray,
    ridges: np.ndarray,
    alpha: np.ndarray,
    width: float = 244.0,
    height: float = 244.0,
    num_lines: int = 74,
    samples_x: int = 128,
) -> str:
    """Convert tone + DoG ridges into crisp ivory-on-cobalt cyanotype SVG path ribbons."""

    def resample(arr: np.ndarray) -> np.ndarray:
        return (
            np.asarray(
                Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "L").resize(
                    (samples_x, num_lines), Image.Resampling.LANCZOS
                ),
                dtype=np.float32,
            )
            / 255.0
        )

    t_s, r_s, a_s = resample(tone), resample(ridges), resample(alpha)
    pitch = height / num_lines
    dx = width / (samples_x - 1)
    cmds: list[str] = []

    def emit_segment(top_pts: list[tuple[float, float]], bot_pts: list[tuple[float, float]]) -> None:
        if len(top_pts) < 2:
            return
        pts = top_pts + list(reversed(bot_pts))
        parts = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
        parts.extend(f"L{px:.1f},{py:.1f}" for px, py in pts[1:])
        parts.append("Z")
        cmds.append("".join(parts))

    for row in range(num_lines):
        cy = (row + 0.5) * pitch
        top_pts: list[tuple[float, float]] = []
        bot_pts: list[tuple[float, float]] = []
        for col in range(samples_x):
            al = float(a_s[row, col])
            if al < 0.20:
                wgt = 0.0
            else:
                engraved = max(0.0, min(1.0, float(t_s[row, col]) - 0.92 * float(r_s[row, col])))
                wgt = (0.12 + 0.88 * (engraved ** 1.28)) * al

            if wgt < 0.085:
                emit_segment(top_pts, bot_pts)
                top_pts, bot_pts = [], []
                continue

            half_h = (pitch * 0.42) * min(1.0, wgt ** 0.90)
            px = col * dx
            top_pts.append((px, cy - half_h))
            bot_pts.append((px, cy + half_h))

        emit_segment(top_pts, bot_pts)

    return "".join(cmds)


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORTRAIT
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    im = Image.open(src).convert("RGB")
    mask = segment_subject(im)
    tone, ridges, alpha = build_tone_and_ridges(im, mask)

    payload = {
        "width": 244,
        "height": 244,
        "lines": 74,
        "cyanotype": vectorize_cyanotype(tone, ridges, alpha),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote cyanotype engraved vector portrait to {out} ({len(payload['cyanotype']):,} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
