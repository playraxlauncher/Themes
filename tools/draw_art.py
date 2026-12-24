#!/usr/bin/env python3
"""Draw the pictures the themes ship, and cut their fonts down to size.

Nothing here was painted by hand or taken from anywhere: a picture that is
made can be made again, larger or in another colour, by changing a number.

    python3 tools/draw_art.py               # every picture
    python3 tools/draw_art.py arcade fern   # those themes' only
    python3 tools/draw_art.py --fonts       # the fonts as well (needs fonttools, and the originals installed)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

THEMES = Path(__file__).resolve().parents[1] / "themes"


def rgb(text: str) -> np.ndarray:
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], float)


def save(picture: Image.Image, theme: str, name: str, **how) -> None:
    path = THEMES / theme / "assets" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    picture.save(path, optimize=True, **how)
    print(f"  {theme}/{name}  {picture.size[0]}x{picture.size[1]}  {path.stat().st_size // 1024} KiB")


def noise(w: int, h: int, cell: float, seed: int, octaves: int = 4) -> np.ndarray:
    """Soft hills between nought and one."""
    rng = np.random.default_rng(seed)
    out, weight, total = np.zeros((h, w)), 1.0, 0.0
    for _ in range(octaves):
        grid = rng.random((int(h / cell) + 3, int(w / cell) + 3))
        y, x = np.arange(h) / cell, np.arange(w) / cell
        j, i, v, u = y.astype(int), x.astype(int), (y % 1)[:, None], (x % 1)[None, :]
        u, v = u * u * u * (u * (6 * u - 15) + 10), v * v * v * (v * (6 * v - 15) + 10)
        top = grid[j][:, i] * (1 - u) + grid[j][:, i + 1] * u
        foot = grid[j + 1][:, i] * (1 - u) + grid[j + 1][:, i + 1] * u
        out += weight * (top * (1 - v) + foot * v)
        total += weight
        weight, cell = weight / 2, max(2.0, cell / 2)
    return out / total


# ── launcher themes ──────────────────────────────────────────────────────────
def paper() -> None:
    """The tooth of the paper: a tile of faint fibres, darker and lighter."""
    n = 320
    rng = np.random.default_rng(3)
    grain = rng.normal(0, 1, (n, n))
    # Rolled round at the edges as it is softened, so that the tile has none.
    soft = sum(np.roll(grain, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-2, -1, 0, 1, 2)) / 15
    a = np.clip(np.abs(soft) * 62, 0, 40)
    out = np.dstack([np.where(soft > 0, 70, 255)] * 3 + [a]).astype(np.uint8)
    save(Image.fromarray(out, "RGBA"), "paper", "grain.png")


def fjord() -> None:
    """Four ridges, each nearer and darker than the one behind it."""
    w, h, up = 1920, 620, 2
    out = Image.new("RGBA", (w * up, h * up))
    for k, (foot, tall, colour, alpha, seed) in enumerate(((0.42, 0.62, "#2a5068", 74, 5), (0.58, 0.52, "#1c3c52", 120, 11),
                                                           (0.76, 0.42, "#11293a", 170, 23), (0.93, 0.30, "#0a1a27", 220, 31))):
        rough = noise(w * up, 2, 300 * up / (1 + k * 0.35), seed, 6)[0]
        sharp = 1 - np.abs(rough * 2 - 1)                    # folded over, hills have ridges
        line = h * up * (foot - tall * (sharp - 0.45))
        layer = Image.new("RGBA", out.size)
        points = [(0, h * up), *((x, float(line[x])) for x in range(0, w * up, 3)), (w * up, h * up)]
        ImageDraw.Draw(layer).polygon(points, fill=(*(int(c) for c in rgb(colour)), alpha))
        out.alpha_composite(layer)
    save(out.resize((w, h), Image.Resampling.LANCZOS).quantize(200, dither=Image.Dither.NONE), "fjord", "ridges.png")


def phosphor() -> None:
    """One line in three a little darker."""
    tile = Image.new("RGBA", (3, 3))
    for x in range(3):
        tile.putpixel((x, 2), (0, 0, 0, 90))
    save(_tiled(tile, 16), "phosphor", "scan.png")


def _tiled(tile: Image.Image, times: int) -> Image.Image:
    out = Image.new("RGBA", (tile.width * times, tile.height * times))
    for x in range(times):
        for y in range(times):
            out.paste(tile, (x * tile.width, y * tile.height))
    return out


def blossom() -> None:
    """Petals coming down, the nearest of them out of focus."""
    w, h = 1920, 1200
    rng = np.random.default_rng(12)
    out = Image.new("RGBA", (w, h))
    for blur, count, size, alpha in ((0.6, 34, 16, 120), (3.0, 16, 30, 95), (12.0, 7, 70, 70)):
        layer = Image.new("RGBA", (w, h))
        for _ in range(count):
            s = size * rng.uniform(0.7, 1.3)
            petal = Image.new("RGBA", (int(s * 5), int(s * 5)))
            pen = ImageDraw.Draw(petal)
            c = petal.width / 2
            points = []
            for t in np.linspace(0, 2 * math.pi, 60):
                r = s * (1 - 0.42 * math.cos(t)) * (1 - 0.16 * math.exp(-((t - math.pi) / 0.22) ** 2))
                points.append((c + r * math.cos(t) * 1.25, c + r * math.sin(t) * 0.72))
            tone = rgb("#f29bb8") + (rgb("#f7c9da") - rgb("#f29bb8")) * rng.random()
            pen.polygon(points, fill=(*(int(v) for v in tone), alpha))
            petal = petal.rotate(rng.uniform(0, 360), Image.Resampling.BICUBIC)
            layer.alpha_composite(petal, (int(rng.uniform(0, w - petal.width)), int(rng.uniform(0, h - petal.height))))
        out.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
    save(out.resize((1600, 1000), Image.Resampling.LANCZOS), "blossom", "petals.png")


def fern() -> None:
    """The contour lines of country nobody has walked, every fifth a little stronger."""
    w, h = 1920, 1200
    height = noise(w, h, 420, 8, 4) * 26
    slope = np.hypot(*np.gradient(height)) + 1e-4
    away = np.abs(height - np.round(height)) / slope          # in pixels, whatever the slope
    line = np.clip(1.25 - away, 0, 1)
    strong = np.round(height).astype(int) % 5 == 0
    a = line * np.where(strong, 46, 24)
    out = np.dstack([np.full((h, w), c) for c in rgb("#b9c7a0")] + [a]).astype(np.uint8)
    save(Image.fromarray(out, "RGBA"), "fern", "contours.png")


def nebula() -> None:
    """Dust with light in it, and a few stars in front."""
    w, h = 1600, 1000
    cloud = noise(w, h, 460, 14, 5) * (0.5 + 0.8 * noise(w, h, 700, 31, 3))
    a = np.clip((cloud - 0.42) * 2.6, 0, 1) ** 1.6 * 96
    mix = np.clip(noise(w, h, 600, 6, 2) * 1.6 - 0.3, 0, 1)[..., None]
    colour = rgb("#6a4cf0") + (rgb("#d977ff") - rgb("#6a4cf0")) * mix
    rng = np.random.default_rng(21)
    for _ in range(170):
        y, x, bright = int(rng.uniform(1, h - 1)), int(rng.uniform(1, w - 1)), rng.uniform(40, 170)
        a[y, x], colour[y, x] = max(a[y, x], bright), rgb("#efe4ff")
    save(Image.fromarray(np.dstack([colour, a]).astype(np.uint8), "RGBA").quantize(220, dither=Image.Dither.NONE),
         "nebula", "dust.png")


# ── console themes ───────────────────────────────────────────────────────────
def _strands(w: int, h: int, count: int, foot: float, spread: float, seed: int, colour: str, strength: float,
             width: float) -> np.ndarray:
    """Lines of light that run side by side, cross and part again. The light they add, as one layer."""
    x = np.arange(w) / w
    yy = np.arange(h)[:, None]
    rng = np.random.default_rng(seed)
    a, b, c = rng.uniform(0, 6.28, 3)
    out = np.zeros((h, w))
    for k in range(count):
        s = k / max(1, count - 1) - 0.5
        line = foot + 0.075 * np.sin(x * 4.4 + a + s * 1.5) + 0.05 * np.sin(x * 8.1 + b - s * 2.4)
        line = (line + s * spread * (0.35 + 0.65 * np.sin(x * 3.3 + c) ** 2)) * h
        out += np.exp(-((yy - line[None, :]) / width) ** 2) * (1 - abs(s) * 1.1)
    return np.clip(out * strength, 0, 1)[..., None] * rgb(colour)


def _light(picture: np.ndarray, theme: str, name: str) -> None:
    """A layer that only adds light, as white of more or less strength."""
    strength = np.clip(picture.max(axis=2), 0, 255)
    colour = np.where(strength[..., None] > 0, picture / np.maximum(strength, 1)[..., None] * 255, 255)
    out = np.dstack([np.clip(colour, 0, 255), strength]).astype(np.uint8)
    save(Image.fromarray(out, "RGBA").resize((1920, 1080), Image.Resampling.LANCZOS), theme, name)


def crossbar() -> None:
    """One broad ribbon, folded over itself, with a bright hem."""
    w, h = 1280, 720
    out = _strands(w, h, 46, 0.60, 0.26, 5, "#cfe6ff", 0.055, 9.0)
    out += _strands(w, h, 3, 0.60, 0.26, 5, "#ffffff", 0.30, 1.5)
    out += _strands(w, h, 26, 0.68, 0.18, 12, "#8fc4ff", 0.05, 13.0)
    _light(out, "crossbar", "ribbon.png")


def undertow() -> None:
    """Thin currents across deep water, and what drifts in them."""
    w, h = 1280, 720
    out = sum((_strands(w, h, 9, foot, spread, seed, colour, 0.20, 1.1) for foot, spread, seed, colour in (
        (0.30, 0.20, 3, "#7fb4ff"), (0.66, 0.30, 8, "#a9ceff"), (0.80, 0.16, 19, "#5f9cff"))), np.zeros((h, w, 3)))
    out += _strands(w, h, 30, 0.70, 0.40, 8, "#4d8fff", 0.03, 24.0)
    motes = Image.new("L", (w, h))
    pen, rng = ImageDraw.Draw(motes), np.random.default_rng(44)
    for _ in range(90):
        x, y, r = rng.uniform(0, w), rng.uniform(h * 0.2, h), rng.uniform(0.6, 2.6)
        pen.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.uniform(30, 120)))
    out += np.asarray(motes.filter(ImageFilter.GaussianBlur(0.8))).astype(float)[..., None]
    _light(out, "undertow", "currents.png")


def blades() -> None:
    """Rings round a point off to the side, wide apart and very faint."""
    w, h, up = 1920, 1080, 2
    out = Image.new("RGBA", (w * up, h * up))
    cx, cy = w * up * 0.80, h * up * 0.40
    for r, wide, ink in ((190, 70, (90, 158, 15, 46)), (330, 26, (255, 255, 255, 150)), (420, 120, (255, 255, 255, 80)),
                                        (640, 18, (90, 158, 15, 34)), (760, 190, (120, 140, 130, 26)), (1080, 90, (255, 255, 255, 70)),
                                        (1320, 260, (120, 140, 130, 20))):
        a, b = r * up, (r + wide) * up
        ring = Image.new("L", out.size)
        inner = ImageDraw.Draw(ring)
        inner.ellipse((cx - b, cy - b, cx + b, cy + b), fill=ink[3])
        inner.ellipse((cx - a, cy - a, cx + a, cy + a), fill=0)
        layer = Image.new("RGBA", out.size, (*ink[:3], 0))
        layer.putalpha(ring)
        out.alpha_composite(layer)
    save(out.resize((w, h), Image.Resampling.LANCZOS), "blades", "rings.png")


def channels() -> None:
    """The fine lines of an old television, on white."""
    tile = Image.new("RGBA", (4, 4))
    for x in range(4):
        tile.putpixel((x, 3), (90, 120, 140, 16))
    save(_tiled(tile, 16), "channels", "lines.png")


def arcade() -> None:
    """A sun going down behind a floor of light."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    line = h * 0.62                                           # the horizon
    t = np.clip(yy / line, 0, 1)[..., None]
    out = rgb("#0b0520") + (rgb("#2a0b4a") - rgb("#0b0520")) * np.minimum(1, t * 1.5)
    out += (rgb("#8f1d6e") - out) * np.clip(t - 0.55, 0, 1) ** 1.5 * 1.9
    rng = np.random.default_rng(2)
    for _ in range(260):
        x, y, s = rng.uniform(0, w), rng.uniform(0, line * 0.72) ** 1.0, rng.uniform(0.5, 1.5)
        y0, x0 = int(y), int(x)
        out[max(0, y0 - 1):y0 + 2, max(0, x0 - 1):x0 + 2] += 70 * s * rng.random()
    cx, cy, r = w / 2, line - h * 0.165, h * 0.375
    d = np.hypot(xx - cx, yy - cy)
    sun = np.clip(r - d + 0.5, 0, 1)
    up = np.clip((yy - (cy - r)) / (2 * r), 0, 1)
    # Cut by bars that get wider on the way down.
    bar = (up * 11) % 1
    sun *= np.where(up > 0.42, np.clip((bar - (up - 0.42) * 0.95) * 26, 0, 1), 1.0)
    colour = rgb("#ffd66b") + (rgb("#ff2f8e") - rgb("#ffd66b")) * np.clip(up * 1.25, 0, 1)[..., None]
    glow = np.exp(-np.clip(d - r, 0, None) / (h * 0.11))[..., None] * 0.42
    out += (rgb("#ff2f8e") - out) * glow * (yy < line)[..., None]
    out += (colour - out) * (sun * (yy < line))[..., None] * 0.92
    # The floor: lines to one point, and lines across that crowd together at the horizon.
    below = yy >= line
    depth = np.where(below, (h - line) / np.maximum(yy - line, 0.35), 0)
    floor = rgb("#0a0418") + (rgb("#230a3e") - rgb("#0a0418")) * np.clip(1 / np.maximum(depth, 1e-3), 0, 1)[..., None]
    across, along = depth * 2.4, (xx - cx) / (w * 0.052) * np.maximum(depth, 1e-3) * 0.62
    wide_a = np.gradient(across, axis=0)
    a1 = np.clip(1.4 - np.abs(across - np.round(across)) / (np.abs(wide_a) + 1e-6), 0, 1)
    a2 = np.clip(1.4 - np.abs(along - np.round(along)) / (np.maximum(depth, 1e-3) * 0.62 / (w * 0.052)), 0, 1)
    fade = np.clip((yy - line) / (h * 0.11), 0, 1) ** 0.6
    grid = (np.maximum(a1 * np.clip(3.4 / np.maximum(depth, 1e-3), 0, 1), a2) * fade)[..., None]
    floor = floor + (rgb("#21c8ee") - floor) * grid * 0.60
    out = np.where(below[..., None], floor, out)
    seam = np.exp(-np.abs(yy - line) / 5.0)[..., None]
    out += (rgb("#ff9ad0") - out) * seam * 0.8
    out += rng.normal(0, 1.2, (h, w, 1))                      # or the sky comes out in stripes
    save(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).quantize(256, dither=Image.Dither.FLOYDSTEINBERG),
         "arcade", "horizon.png")


def aurora() -> None:
    """Curtains of light over a dark shore."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    t = (yy / h)[..., None]
    out = rgb("#050b16") + (rgb("#0c2230") - rgb("#050b16")) * t ** 1.4
    rng = np.random.default_rng(9)
    for _ in range(420):
        y, x = int(rng.uniform(0, h * 0.8)), int(rng.uniform(0, w))
        out[y:y + rng.integers(1, 3), x:x + rng.integers(1, 3)] += rng.uniform(20, 120)
    x = np.arange(w)
    for foot, tall, one, two, strength, seed in ((0.60, 0.50, "#3df0a8", "#5a5cf0", 0.62, 4), (0.44, 0.42, "#2fd6c6", "#8a52e8", 0.44, 17),
                                                 (0.72, 0.36, "#54f58a", "#2f8ff0", 0.34, 29)):
        wave = noise(w, 2, 620, seed, 3)[0]
        fine = noise(w, 2, 70, seed + 1, 3)[0]
        base = h * (foot + (wave - 0.5) * 0.55)
        rise = h * tall * (0.55 + 0.9 * fine)
        up = (base[None, :] - yy) / rise[None, :]             # nought at the hem, one where it is gone
        rays = 0.45 + 0.55 * noise(w, 2, 24, seed + 2, 2)[0][None, :]
        light = np.where(up > 0, np.exp(-up * 2.7) * rays, np.exp(up * 26))
        light *= (0.35 + 0.65 * np.clip(noise(w, 2, 480, seed + 3, 2)[0] * 1.7 - 0.35, 0, 1))[None, :]
        colour = rgb(one) + (rgb(two) - rgb(one)) * np.clip(up * 1.3, 0, 1)[..., None]
        out += colour * (light * strength)[..., None] * 0.72
    picture = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    a = np.asarray(picture).astype(float)
    shore = h * (0.90 + 0.10 * (noise(w, 2, 380, 40, 5)[0] - 0.62))
    a = np.where((yy > shore[x][None, :])[..., None], rgb("#04090f"), a)
    a += rng.normal(0, 1.3, (h, w, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "aurora", "aurora.jpg", quality=88)


# ── fonts ────────────────────────────────────────────────────────────────────
NOTO, JETBRAINS = Path("/usr/share/fonts/noto"), Path("/usr/share/fonts/TTF")
LICENCES = {"noto": Path("/usr/share/licenses/noto-fonts/LICENSE"),
            "jetbrains": Path("/usr/share/licenses/ttf-jetbrains-mono-nerd/OFL.txt")}
FONTS = {
    ("paper", "cinema"): ("noto", [(NOTO / f"NotoSerifDisplay-{s}.ttf", f"NotoSerifDisplay-{s}.ttf", "")
                                   for s in ("Medium", "Bold")]),
    ("fern",): ("noto", [(NOTO / f"NotoSerif-{s}.ttf", f"NotoSerif-{s}.ttf", "") for s in ("Medium", "Bold")]),
    ("phosphor", "arcade", "terminal", "cartridge"): ("jetbrains", [
        (JETBRAINS / f"JetBrainsMonoNerdFontMono-{s}.ttf", f"JetBrainsMono-{s}.ttf", "JetBrains Mono") for s in ("Regular", "Bold")]),
}


def fonts() -> None:
    """Latin, Greek, Cyrillic and punctuation: a tenth of the size, and every language Playrax speaks."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    keep = [*range(0x20, 0x250), *range(0x370, 0x400), *range(0x400, 0x530), *range(0x1E00, 0x1F00),
            *range(0x2000, 0x2070), 0x20AC, 0x2116, 0x2122, *range(0x2190, 0x2194), 0x2212, 0x2260, 0x2264, 0x2265]
    for themes, (licence, files) in FONTS.items():
        for origin, name, family in files:
            font = TTFont(origin)
            options = subset.Options(layout_features=["*"], hinting=False, notdef_outline=True, name_IDs=["*"])
            cutter = subset.Subsetter(options)
            cutter.populate(unicodes=keep)
            cutter.subset(font)
            if family:                                        # only its own letters are left, so its own name
                style = name.rsplit("-", 1)[1][:-4]
                for record in list(font["name"].names):
                    if record.nameID in (16, 17, 21, 22, 25):
                        font["name"].removeNames(nameID=record.nameID)
                for number, text in ((1, family), (2, style), (4, f"{family} {style}".replace(" Regular", "")),
                                     (6, f"{family.replace(' ', '')}-{style}")):
                    font["name"].setName(text, number, 3, 1, 0x409)
                    font["name"].setName(text, number, 1, 0, 0)
            for theme in themes:
                out = THEMES / theme / "assets" / name
                font.save(out)
                (out.parent / f"OFL-{licence}.txt").write_bytes(LICENCES[licence].read_bytes())
                print(f"  {theme}/{name}  {out.stat().st_size // 1024} KiB")


PICTURES = (paper, fjord, phosphor, blossom, fern, nebula, arcade, aurora, crossbar, undertow, blades, channels)


def main() -> int:
    wanted = [a for a in sys.argv[1:] if not a.startswith("-")]
    for draw in PICTURES:
        if not wanted or draw.__name__ in wanted:
            draw()
    if "--fonts" in sys.argv:
        fonts()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
