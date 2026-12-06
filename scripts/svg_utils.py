"""Camo-safe pure-SVG primitives and helper components."""

from __future__ import annotations

from xml.sax.saxutils import escape as _xml_escape

from scripts.palette import FONT_MONO, FONT_SANS, Theme

REDUCED_MOTION_CSS = (
    "@media (prefers-reduced-motion: reduce) { "
    "*, *::before, *::after { animation: none !important; transition: none !important; } "
    "}"
)


def esc(text: str) -> str:
    """Escape text for safe interpolation inside XML elements and attributes."""
    return _xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def estimate_text_width(text: str, font_size: float, mono: bool = False) -> float:
    """Conservative text width estimate so pills never clip across OS fonts."""
    if mono:
        return len(text) * font_size * 0.635
    total = 0.0
    for ch in text:
        if ch in "ilI1.,:;'|![]()· ":
            total += 0.34
        elif ch in "mwMW@%&":
            total += 0.84
        elif ch.isupper():
            total += 0.67
        elif ch.isdigit():
            total += 0.58
        else:
            total += 0.54
    return total * font_size


def svg_document(
    width: int,
    height: int,
    title: str,
    body: str,
    defs: str = "",
    css: str = "",
    animated: bool = False,
) -> str:
    """Wrap SVG markup with explicit dimensions, XML header, a11y title, and motion guard."""
    base_css = (
        f".sans {{ font-family: {FONT_SANS}; }}\n"
        f".mono {{ font-family: {FONT_MONO}; }}\n"
        ".tnum { font-variant-numeric: tabular-nums; }\n"
    )
    extra_css = f"{css.strip()}\n" if css.strip() else ""
    motion_css = f"{REDUCED_MOTION_CSS}\n" if animated else ""
    style_block = f"  <style>\n{base_css}{extra_css}{motion_css}  </style>\n"
    defs_block = f"  <defs>\n{defs.rstrip()}\n  </defs>\n" if defs.strip() else ""
    safe_title = esc(title)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        f"{style_block}"
        f"{defs_block}"
        f"{body.rstrip()}\n"
        "</svg>\n"
    )


def pill(
    x: float,
    y: float,
    label: str,
    fill: str,
    text_color: str,
    stroke: str = "",
    font_size: float = 10.0,
    height: float = 21.0,
    px: float = 8.5,
    mono: bool = True,
    bold: bool = False,
    rx: float | None = None,
) -> tuple[str, float]:
    """Render a rounded tag pill and return ``(svg_markup, width)``."""
    tw = estimate_text_width(label, font_size, mono=mono)
    w = round(tw + px * 2, 1)
    radius = round(height / 2 if rx is None else rx, 1)
    stroke_attr = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
    cls = "mono" if mono else "sans"
    weight = "600" if bold else "500"
    cy = round(y + height / 2 + font_size * 0.34, 1)
    cx = round(x + w / 2, 1)
    markup = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{height:.1f}" '
        f'rx="{radius:.1f}" fill="{fill}"{stroke_attr}/>'
        f'<text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" class="{cls}" '
        f'font-size="{font_size:.1f}" font-weight="{weight}" fill="{text_color}">'
        f"{esc(label)}</text>"
    )
    return markup, w


def section_header(
    t: Theme,
    num: str,
    label: str,
    caption: str,
    width: int = 880,
    y: float = 16.0,
) -> str:
    """Render a crisp editorial section rule: ``[01] LABEL ──────── caption``."""
    num_w = 24.0
    label_x = num_w + 10.0
    label_w = estimate_text_width(label, 10.5, mono=True) + len(label) * 0.9
    rule_x1 = round(label_x + label_w + 12.0, 1)
    cap_w = estimate_text_width(caption, 10.0, mono=True) if caption else 0.0
    rule_x2 = round(width - cap_w - (14.0 if caption else 0.0), 1)
    rule_y = round(y + 9.0, 1)
    parts = [
        f'  <rect x="0" y="{y:.1f}" width="{num_w:.1f}" height="18" rx="5" '
        f'fill="{t.cobalt_soft}" stroke="{t.border}" stroke-width="0.9"/>',
        f'  <text x="{num_w / 2:.1f}" y="{y + 12.6:.1f}" text-anchor="middle" '
        f'class="mono tnum" font-size="9.5" font-weight="600" fill="{t.cobalt}">{esc(num)}</text>',
        f'  <text x="{label_x:.1f}" y="{y + 12.6:.1f}" class="mono" font-size="10.5" '
        f'font-weight="600" letter-spacing="0.9" fill="{t.ink}">{esc(label)}</text>',
    ]
    if rule_x2 > rule_x1 + 20:
        parts.append(
            f'  <line x1="{rule_x1:.1f}" y1="{rule_y:.1f}" x2="{rule_x2:.1f}" '
            f'y2="{rule_y:.1f}" stroke="{t.border}" stroke-width="1"/>'
        )
    if caption:
        parts.append(
            f'  <text x="{width:.1f}" y="{y + 12.5:.1f}" text-anchor="end" class="mono" '
            f'font-size="9.8" fill="{t.ink_muted}">{esc(caption)}</text>'
        )
    return "\n".join(parts)


def monogram_badge(t: Theme, x: float, y: float, size: float = 36.0, grad_id: str = "monoGrad") -> str:
    """Render Abdullah's 'A.' portfolio monogram inside a rounded cobalt-ink badge."""
    rx = round(size * 0.27, 1)
    font_size = round(size * 0.56, 1)
    ax = round(x + size * 0.43, 1)
    ay = round(y + size * 0.70, 1)
    dot_x = round(x + size * 0.74, 1)
    dot_y = round(y + size * 0.67, 1)
    dot_r = round(size * 0.085, 1)
    return (
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" '
        f'rx="{rx:.1f}" fill="url(#{grad_id})"/>\n'
        f'  <rect x="{x + 0.5:.1f}" y="{y + 0.5:.1f}" width="{size - 1:.1f}" height="{size - 1:.1f}" '
        f'rx="{max(rx - 0.5, 1):.1f}" fill="none" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>\n'
        f'  <text x="{ax:.1f}" y="{ay:.1f}" text-anchor="middle" class="sans" '
        f'font-size="{font_size:.1f}" font-weight="800" fill="#FFFFFF">A</text>\n'
        f'  <circle cx="{dot_x:.1f}" cy="{dot_y:.1f}" r="{dot_r:.1f}" fill="{t.mono_dot}"/>'
    )
