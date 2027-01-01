#!/usr/bin/env python3
"""Look every theme over before it is published.

That it says what it has to, that what it names is there and is something
Playrax knows, that a font comes with its licence – and that it can be read:
every colour that has words in it is measured against what is behind it.

    python3 tools/check_themes.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import locales  # noqa: E402 – beside this one

REPO = Path(__file__).resolve().parents[1]
THEMES = REPO / "themes"

# What Playrax knows. ``tests/test_themes.py`` compares these with Playrax itself, where there is one to ask.
COLORS = {"base", "surface", "raised", "elevated", "input", "accent", "accent2", "play", "play2", "text", "text_muted",
          "text_faint", "border", "success", "warning", "danger"}
METRICS = {"radius", "radius_small", "radius_large", "border_width", "padding_x", "padding_y", "control_height",
           "scrollbar", "font_size", "font_size_small", "font_size_title", "row_height", "icon_weight", "hero_height",
           "sidebar_width", "hero_margin", "sidebar_margin", "letter_spacing"}
STYLES = {"sidebar": {"panel", "floating", "plain"}, "side": {"left", "right"}, "navigation": {"library", "top"},
          "rows": {"tint", "solid", "outline", "line"}, "buttons": {"soft", "outline", "flat", "raised"},
          "primary": {"solid", "gradient", "outline"}, "tabs": {"pills", "underline", "segments"},
          "hero": {"full", "framed"}, "headings": {"upper", "plain"}, "rule": {"fade", "line", "short", "none"}}
BACKDROP = {"colors", "angle", "glow", "image", "fit", "opacity"}
CONSOLE = {
    "colors": {"background", "text", "text_muted", "text_faint", "accent", "accent2", "panel", "shade", "favorite",
               "running"},
    "background": {"art", "art_opacity", "shade", "shade_left", "colors", "angle", "glow", "image", "fit", "opacity",
                   "tint", "pattern", "pattern_opacity", "vignette", "letterbox", "moves", "moves_speed", "moves_strength",
                   "moves_colors"},
    "cards": {"art", "width", "ratio", "gap", "radius", "grow", "dim", "outline", "glow", "shadow", "reflect", "names",
              "place", "tint", "levels", "pixels"},
    "header": {"title", "size", "clock", "note"},
    "details": {"size", "align", "logo", "info", "hints", "capitals"},
    "motion": {"time"},
}
MENU = {
    "colors": {"background", "text", "text_muted", "text_faint", "accent", "accent2", "card", "shade", "playing", "online", "danger"},
    "panel": {"opacity", "radius", "border", "shadow", "glass", "glass_opacity", "tint", "colors", "angle"},
    "cards": {"radius"},
    "focus": {"style", "width", "grow"},
    "rail": {"shape", "size", "words"},
    "backdrop": {"dim", "art"},
    "style": {"accent", "light", "capitals", "clock"},
    "motion": {"pace"},
}
MENU_LAYOUTS = {"side", "bar", "board", "cross"}
OVERLAY_LAYOUTS = {"windows", "ribbon", "drawer", "board", "station"}      # a theme for the keyboard's overlay has the menu's parts
MENU_WORDS = {("focus", "style"): {"ring", "fill", "glow", "line"}, ("rail", "shape"): {"round", "square", "plain"}, ("rail", "words"): {"chosen", "all", "none"}, ("style", "accent"): {"own", "game"}}
LAYOUTS = {"grid", "shelf", "wheel", "list", "cross", "tiles", "strip", "home", "blades", "dock", "channels", "capsules"}
MOVES = {"none", "ribbon", "currents", "motes", "embers", "glow", "rings", "lines"}
ABOUT = {"key", "kind", "name", "version", "author", "description", "tags", "playrax", "preview", "license", "homepage",
         "dark", "extends", "fonts", "colors"}
FONTS = {"sans", "mono", "display", "files", "fallback"}

#: The least contrast words may have with what is behind them. 4.5 is what the
#: web's guidelines ask of ordinary text and 3 of large or unimportant text.
READABLE = {"text": 7.0, "text_muted": 4.5, "text_faint": 3.0}


def colour(text: str) -> tuple[float, float, float, float] | None:
    text = str(text).strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", text):
        return (*(int(text[i:i + 2], 16) / 255 for i in (1, 3, 5)), 1.0)
    found = re.fullmatch(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)", text)
    return (*(int(found[i]) / 255 for i in (1, 2, 3)), float(found[4])) if found else None


def over(top, under) -> tuple[float, float, float, float]:
    """What a colour that can be seen through looks like on another."""
    return (*(a * top[3] + b * (1 - top[3]) for a, b in zip(top[:3], under[:3], strict=True)), 1.0)


def contrast(one, other) -> float:
    def light(c) -> float:
        r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c[:3])
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    a, b = sorted((light(one), light(other)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def _reads(problems: list[str], where: str, words: str, ink, paper, least: float) -> None:
    got = contrast(over(ink, paper), paper)
    if got < least:
        problems.append(f"{where}: {words} has a contrast of {got:.1f}, and needs {least:g}")


#: Ways a stylesheet has of making a button disappear, and what they are said about.
GONE = re.compile(r"(?<![\w-])(?:max-|min-)?(?:width|height|font-size)\s*:\s*0(?:px|pt|em)?\s*(?:;|!|$)|display\s*:\s*none"
                  r"|visibility\s*:\s*hidden|(?<![\w-])opacity\s*:\s*0(?:\.0+)?\s*(?:;|$)", re.IGNORECASE)
BUTTONS = re.compile(r"QToolButton|QPushButton|QAbstractButton|QWidget|QDialog|(?:^|[\s,>])\*|#\w*settings", re.IGNORECASE)


def way_out(folder: Path, theme: dict) -> list[str]:
    """Settings has to be there to be pressed, whatever a theme does: it is how somebody gets rid of the theme."""
    problems = []
    sheets = [(p.name, p.read_text(encoding="utf-8", errors="replace")) for p in sorted(folder.rglob("*.qss"))]
    for sheet, text in [*sheets, ("theme.json", str(theme.get("qss") or ""))]:
        text = re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL)
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
            # A part of a button, its arrow say, may go. So may an extension's own.
            whole = [one for one in selector.split(",") if "::" not in one and "[extension=" not in one]
            if any(BUTTONS.search(one) for one in whole) and GONE.search(body.strip()):
                problems.append(f"{folder.name}: {sheet} makes buttons disappear, and Settings is one "
                                f"({' '.join(selector.split())[:60]})")
    layout = folder / str(theme.get("layout") or "layout.py")
    if theme.get("kind", "launcher") == "launcher" and layout.is_file():
        code = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(layout.parent.rglob("*.py")))
        if not re.search(r"open\(\s*[\"']settings[\"']|open_settings|\blibrary_panel\b|\.entries\(\)", code):
            problems.append(f"{folder.name}: its window has no way to Settings. Show Playrax's library_panel, a button "
                            "that calls host.open(\"settings\"), or everything in host.entries()")
    return problems


def sketched(name: str, shapes) -> list[str]:
    """The drawing on a theme's card in the settings: ``[x, y, width, height, colour, radius]``, on 150 by 100."""
    problems = []
    for n, shape in enumerate(shapes or [], 1):
        fits = isinstance(shape, list) and len(shape) in (5, 6) and all(isinstance(v, (int, float)) for v in [*shape[:4], *shape[5:]])
        inks = (shape[4] if isinstance(shape[4], list) else [shape[4]]) if fits else []
        if not fits or not all(isinstance(i, str) and (i in COLORS or colour(i) is not None) for i in inks):
            problems.append(f"{name}: shape {n} of the sketch is not [x, y, width, height, colour, radius]")
    return problems


def check(folder: Path) -> list[str]:
    name, problems = folder.name, []
    try:
        theme = json.loads((folder / "theme.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"{name}: theme.json could not be read – {exc}"]
    if theme.get("key") != name:
        problems.append(f"{name}: the theme says its key is {theme.get('key')!r}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{1,40}", name):
        problems.append(f"{name}: a key is lowercase letters, digits, - and _")
    for need in ("name", "version", "author", "description", "playrax", "preview"):
        if not theme.get(need):
            problems.append(f"{name}: no {need}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(theme.get("version"))):
        problems.append(f"{name}: {theme.get('version')!r} is not a version like 1.0.0")
    kind = theme.get("kind", "launcher")
    if kind not in ("launcher", "console", "menu", "overlay"):
        return [*problems, f"{name}: kind is launcher, console, menu or overlay, not {kind!r}"]

    def known(said, allowed: set[str], where: str) -> None:
        for odd in sorted(set(said or {}) - allowed):
            problems.append(f"{name}: Playrax has no {where} called {odd!r}")

    said = theme.get("colors") or {}
    known(theme.get("fonts"), FONTS, "part of fonts")
    colours = {}
    for key, value in said.items():
        colours[key] = colour(value)
        if colours[key] is None:
            problems.append(f"{name}: {key} is {value!r}, which is not #rrggbb or rgba(r, g, b, a)")
    if any(c is None for c in colours.values()):
        return problems
    known(said, COLORS if kind == "launcher" else (CONSOLE if kind == "console" else MENU)["colors"], "colour")

    if kind == "launcher":
        known(theme, ABOUT | {"metrics", "style", "backdrop", "qss", "qss_file", "assets", "layout", "shell", "sketch", "options"}, "setting")
        problems += sketched(name, theme.get("sketch"))
        known(theme.get("metrics"), METRICS, "metric")
        known(theme.get("style"), set(STYLES), "style")
        known(theme.get("backdrop"), BACKDROP, "part of a backdrop")
        for key, value in (theme.get("style") or {}).items():
            if key in STYLES and value not in STYLES[key]:
                problems.append(f"{name}: {key} is one of {sorted(STYLES[key])}, not {value!r}")
        pictures = [(theme.get("backdrop") or {}).get("image")]
        if {"base", "text"} <= set(colours):
            base = colours["base"]
            papers = {"base": base} | {p: over(colours[p], base) for p in ("surface", "raised", "elevated", "input")
                                       if p in colours}
            for ink, least in READABLE.items():
                for paper in papers if ink != "text_faint" else ("base", "surface", "raised"):
                    if ink in colours and paper in papers:
                        _reads(problems, name, f"{ink} on {paper}", colours[ink], papers[paper], least)
            for state in ("accent", "success", "warning", "danger"):
                if state in colours:
                    _reads(problems, name, f"{state} on base", colours[state], base, 3.0)
    elif kind in ("menu", "overlay"):
        known(theme, ABOUT | {"layout", *MENU}, "setting")
        for part, names in MENU.items():
            known(theme.get(part), names, f"part of {part}")
        layouts = MENU_LAYOUTS if kind == "menu" else OVERLAY_LAYOUTS
        if theme.get("layout", "bar" if kind == "menu" else "windows") not in layouts:
            problems.append(f"{name}: layout is one of {sorted(layouts)}")
        for (part, one), words in MENU_WORDS.items():
            if (theme.get(part) or {}).get(one, min(words)) not in words:
                problems.append(f"{name}: {one} of {part} is one of {sorted(words)}")
        pictures = []
        if "background" in colours:
            papers = [colours["background"], *filter(None, map(colour, (theme.get("panel") or {}).get("colors") or []))]
            for ink, least in {**READABLE, "accent": 3.0, "playing": 3.0, "online": 3.0, "danger": 3.0}.items():
                for paper in papers if ink in colours else []:
                    _reads(problems, name, f"{ink} on background", colours[ink], paper, least)
    else:
        known(theme, ABOUT | {"layout", *CONSOLE}, "setting")
        for part, names in CONSOLE.items():
            known(theme.get(part), names, f"part of {part}")
        if theme.get("layout", "grid") not in LAYOUTS:
            problems.append(f"{name}: layout is one of {sorted(LAYOUTS)}")
        behind = theme.get("background") or {}
        if behind.get("moves", "none") not in MOVES:
            problems.append(f"{name}: moves is one of {sorted(MOVES)}")
        pictures = [behind.get("image")]
        if "background" in colours:
            for ink, least in READABLE.items():
                if ink in colours:
                    _reads(problems, name, f"{ink} on background", colours[ink], colours["background"], least)

    problems += way_out(folder, theme)
    fonts = (theme.get("fonts") or {}).get("files") or []
    for file in [p for p in pictures if p] + list(fonts):
        if not (folder / "assets" / file).is_file():
            problems.append(f"{name}: assets/{file} is not there")
    if fonts and not list((folder / "assets").glob("OFL*.txt")):
        problems.append(f"{name}: it ships fonts without their licence")
    if theme.get("preview") and not (folder / theme["preview"]).is_file():
        problems.append(f"{name}: {theme['preview']} is not there – run: python3 tools/shoot.py {name}")
    if (folder / "locales").is_dir():
        problems += locales.check(folder, theme)
    size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
    if size > 5 * 1024 * 1024:
        problems.append(f"{name}: {size / 1024 / 1024:.1f} MB is a lot for a theme")
    return problems


def main() -> int:
    problems = []
    folders = sorted(p for p in THEMES.iterdir() if p.is_dir())
    for folder in folders:
        found = check(folder)
        print(f"  {'✗' if found else '✓'} {folder.name}")
        problems += found
    if problems:
        print("\n" + "\n".join(f"  {p}" for p in problems))
        print(f"\n{len(problems)} problem(s).")
        return 1
    for note in (n for folder in folders for n in locales.missing(folder)):
        print(f"  {note}")
    print(f"\n{len(folders)} themes, all in order.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
