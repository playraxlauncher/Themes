#!/usr/bin/env python3
"""Take each theme's ``preview.jpg``: Playrax itself, with the theme on.

Needs a Playrax checkout next to this one, and an Extensions checkout for the
games in the picture. Nothing appears on the screen and nothing of yours is
touched: it runs against an empty data folder that is deleted afterwards.

    python3 tools/shoot.py                 # all of them
    python3 tools/shoot.py paper arcade    # those
    python3 tools/shoot.py --own           # the ones that come with Playrax, into its own checkout
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
THEMES = REPO / "themes"
GAMES = ("hytale", "luanti", "mindustry", "minecraft_java", "minecraft_bedrock", "osu", "roblox_sober",
         "vintage_story", "neverness_to_everness")
#: Which game each is photographed with, where it is not Luanti.
SHOWN = {"cinema": "Hytale", "afterglow": "Hytale", "graphite": "Mindustry", "fern": "Minecraft: Bedrock",
         "vapour": "Hytale", "monolith": "Neverness", "frostgate": "Hytale", "otter": "Mindustry", "nebula": "Neverness",
         "bigscreen": "Hytale", "lumen": "Neverness", "jade": "Minecraft: Bedrock", "undertow": "Minecraft: Java"}
SIZE, KEPT, SMALL = (1600, 990), (1280, 792), (640, 396)
#: Where the pictures of Playrax's own themes go: ``window-<theme>.jpg`` and ``console-<theme>.jpg``.
OWN = REPO.parent / "Playrax" / "assets" / "images" / "themes"


def shoot(keys: list[str]) -> None:
    home = tempfile.mkdtemp(prefix="playrax-shoot-")
    os.environ.update(PLAYRAX_HOME=home, XDG_CACHE_HOME=f"{home}/.cache",
                      # SHOOT_ON=xcb under a headless gamescope has what moves drawn by the graphics card.
                      QT_QPA_PLATFORM=os.environ.get("SHOOT_ON", "offscreen"),
                      DBUS_SESSION_BUS_ADDRESS=f"unix:path={home}/no-bus", PLAYRAX_SILENT="1", PLAYRAX_PADS="0",
                      LOGNAME="player")          # some windows show who is using them, and these pictures are public
    sys.path.insert(0, str(REPO.parent / "Playrax" / "src"))
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication
        qapp = QApplication([])
        from playrax.core import paths, sound, steam
        paths.ensure_dirs()
        steam.installed_apps = lambda **_: []
        sound.play = lambda *_a, **_k: None
        for name in GAMES:
            (paths.EXTENSIONS_DIR / name).symlink_to(REPO.parent / "Extensions" / "extensions" / name)
        for key in keys:
            if ":" not in key:
                (paths.THEMES_DIR / key).symlink_to(THEMES / key)
        from playrax.app import PlayraxApp
        from playrax.core.settings import settings
        from playrax.ui.console_mode import ConsoleMode
        app = PlayraxApp(qapp, start_hidden=False)
        for name in GAMES:
            app.extensions.enable(name)

        def wait(seconds: float) -> None:
            end = time.monotonic() + seconds
            while time.monotonic() < end:
                qapp.processEvents()
                time.sleep(0.005)
        app.window.resize(*SIZE)
        app.window.show()
        wait(0.6)
        app.refresh_library()
        wait(0.6)
        for game in app.library.games():
            if game.name in ("Luanti", "osu!"):
                app.library.set_favorite(game, True)
        with app.library.last_played_store.edit() as played:
            for n, game in enumerate(app.library.games()[:6]):
                played[game.name] = time.time() - n * 2.3 * 86400 - 5400
        app.library.create_collection("With friends")
        for game in app.library.games()[1:6]:
            app.library.set_in_collection(game, "With friends", True)
        app.refresh_library()
        for key in keys:
            own, _, name = key.rpartition(":")
            theme = {"kind": own} if own else json.loads((THEMES / key / "theme.json").read_text(encoding="utf-8"))
            wanted = SHOWN.get(key, "Luanti")
            app.window.select_game(next(g.id for g in app.library.games() if g.name.startswith(wanted)))
            if theme.get("kind") == "console":
                settings.set("console_theme", name)
                view = ConsoleMode(app, None)
                view.resize(*SIZE)
                view.show()
            else:
                settings.set("theme", name)
                view = app.window
            wait(1.8)
            if view is not app.window:
                view.dwell = 0.0               # as when a game has just been chosen: what moves behind it can be seen
                wait(0.6)
            out = OWN / f"{own}-{name}.jpg" if own else THEMES / key / theme["preview"]
            out.parent.mkdir(parents=True, exist_ok=True)
            view.grab().toImage().scaled(*(SMALL if own else KEPT), Qt.AspectRatioMode.IgnoreAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation).save(str(out), "JPEG", 88)
            print(f"  {out.relative_to(REPO.parent)}  {out.stat().st_size // 1024} KiB")
            if view is not app.window:
                view.close()
        sys.stdout.flush()
    finally:
        shutil.rmtree(home, ignore_errors=True)
    os._exit(0)                                # Playrax has threads that would wait for a window


def main() -> int:
    if sys.argv[1:2] == ["--these"]:
        shoot(sys.argv[2:])
    if sys.argv[1:] == ["--own"]:
        sys.path.insert(0, str(REPO.parent / "Playrax" / "src"))
        from playrax.ui import console_theme, theme
        sys.argv[1:] = [*(f"window:{key}" for key in theme.PRESETS), *(f"console:{key}" for key in console_theme.PRESETS)]
    keys = sys.argv[1:] or sorted(p.parent.name for p in THEMES.glob("*/theme.json"))
    # A few Playraxes at once: most of the time is spent waiting for a picture to have faded in.
    many = max(1, min(6, (os.cpu_count() or 2) // 2))
    hands = [keys[i::many] for i in range(many)]
    running = [subprocess.Popen([sys.executable, __file__, "--these", *some], stderr=subprocess.DEVNULL)
               for some in hands if some]
    return max(p.wait() for p in running)


if __name__ == "__main__":
    raise SystemExit(main())
