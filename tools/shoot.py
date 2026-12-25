#!/usr/bin/env python3
"""Take each theme's ``preview.jpg``: Playrax itself, with the theme on.

Needs a Playrax checkout next to this one, and an Extensions checkout for the
games in the picture. Nothing appears on the screen and nothing of yours is
touched: it runs against an empty data folder that is deleted afterwards.

    python3 tools/shoot.py                 # all of them
    python3 tools/shoot.py paper arcade    # those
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
#: And which one the menu lies over.
MENU_SHOWN = {"sidestep": "Neverness", "beacon": "Minecraft: Java", "longwave": "Neverness", "pocket": "Hytale", "nightmarket": "osu!", "teletype": "Mindustry", "sundial": "Vintage", "harbourlight": "Hytale"}
SIZE, KEPT = (1600, 990), (1280, 792)


def a_menu(app, key: str, wait) -> object:
    """The menu of the home button with this theme, over the picture of a game: something plays, and there are achievements. All of it is made up."""
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QImage, QPainter
    from playrax.api.types import ConsolePage, ConsolePlayer, ConsoleRow, Control, HomeCard, HomeItem, HomeRow
    from playrax.core import artwork, power, volume
    from playrax.ui import menu_theme
    from playrax.ui.home_menu import HomeMenu
    from playrax.ui.over_game_window import Panel
    from playrax.core.settings import settings
    games = {g.name: g for g in app.library.games()}
    game = next(g for name, g in games.items() if name.startswith(MENU_SHOWN.get(key, "Hytale")))
    covers = [str(artwork.effective_path(g, "cover")) for g in games.values() if artwork.effective_path(g, "cover")]
    pm, registry = app.processes, app.extensions.registry
    app.friends.stop()
    app.friends.online, app.friends.people = False, {}
    pm.running_ids, pm.steam_step, pm.is_stopping, pm.session_seconds = lambda: [game.id], lambda _k: None, lambda _k: False, lambda _k: 4380
    volume.can, power.can = lambda: True, lambda: ("suspend", "reboot", "poweroff")
    songs = [("Slow Tide", "Harbour Lights"), ("Paper Moons", "Ada Lindqvist"), ("Overgrown", "The Quiet Mile"), ("Low Sun", "Harbour Lights"), ("Kestrel", "Ada Lindqvist"), ("Northbound", "Fernway")]

    def music():
        def control(icon, main=False):
            return Control(icon, icon, lambda: None, main=main, on=icon == "heart_filled")
        return ConsolePage("Music", tint=covers[4], tabs=[("Listen", lambda: [
            ConsolePlayer("Slow Tide", "Harbour Lights", picture=covers[4], share=0.42, small="Evening drive", under="Shoreline", ends=("1:38", "3:52"), id="p", turn=lambda _w: None,
                          controls=[control("shuffle"), control("previous"), control("pause", True), control("next"), control("heart_filled")]),
            HomeRow("Jump back in", head=True), *(ConsoleRow(a, b, picture=covers[(n + 5) % len(covers)], look="cover", id=a) for n, (a, b) in enumerate(songs))]), ("Library", list), ("Search", list)])

    def badges():
        return [ConsoleRow(name, "Finish the first expedition without losing anybody.", "12 %", picture=covers[n % len(covers)], look="badge", dim=n > 13) for n, name in enumerate(["Steady Hand"] * 24)]
    cards = {"music": lambda _g: HomeCard("Slow Tide", "Harbour Lights", name="Music", icon="music", cover=covers[4], share=0.42, playing=True, page=music),
             "trophies": lambda _g: HomeCard("Achievements", "Latest: Steady Hand", "14 / 24", 14 / 24, "trophy", covers[:5], page=lambda: ConsolePage("Achievements", "58 % done", value="14 / 24", share=14 / 24, rows=badges()))}
    entries = [registry.add("home_cards", HomeItem(make, name), owner=name, id=name) for name, make in cards.items()]
    settings.set("menu_theme", key)
    menu = HomeMenu(app, over=True)
    menu._outputs = [volume.Output("a", "Headphones", 0.6, False, True)]
    menu.load()
    theme = menu_theme.current()
    if theme.layout != "board":
        menu.go(1)
        menu.enter()
    panel = Panel(layer=False)
    panel.resize(1920, 1080)
    panel.elapsed = 0.03
    img = QImage(1920, 1080, QImage.Format.Format_ARGB32_Premultiplied)
    for _ in range(90):
        panel.scene.show(menu.state())
        panel.scene.done = False
        img.fill(0)
        p = QPainter(img)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        panel.scene.paint(p)
        p.end()
        wait(0.012)
    out = QImage(1920, 1080, QImage.Format.Format_RGB32)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    behind = QImage(str(artwork.effective_path(game, "hero")))
    share = max(1920 / behind.width(), 1080 / behind.height())
    p.drawImage(QRectF(960 - behind.width() * share / 2, 540 - behind.height() * share / 2, behind.width() * share, behind.height() * share), behind)
    p.drawImage(0, 0, img)
    p.end()
    for entry in entries:
        registry.remove(entry)
    menu.close()
    return out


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
        from playrax.core import paths, sound, steam, steam_friends
        paths.ensure_dirs()
        steam.installed_apps = lambda **_: []
        # Whoever runs this may be signed in to Steam, and their friends have no business in a picture everybody can see.
        steam_friends.Friends.start = steam_friends.Friends._run = lambda *_a, **_k: None
        sound.play = lambda *_a, **_k: None
        for name in GAMES:
            (paths.EXTENSIONS_DIR / name).symlink_to(REPO.parent / "Extensions" / "extensions" / name)
        for key in keys:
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
        settings.set("installed_first", False)     # none of them is, and a wall of four is no wall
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
            theme = json.loads((THEMES / key / "theme.json").read_text(encoding="utf-8"))
            if theme.get("kind") == "menu":
                out = THEMES / key / theme["preview"]
                a_menu(app, key, wait).scaled(1280, 720, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation).save(str(out), "JPEG", 88)
                print(f"  {out.relative_to(REPO)}  {out.stat().st_size // 1024} KiB")
                continue
            wanted = SHOWN.get(key, "Luanti")
            app.window.select_game(next(g.id for g in app.library.games() if g.name.startswith(wanted)))
            if theme.get("kind") == "console":
                settings.set("console_theme", key)
                view = ConsoleMode(app, None)
                view.resize(*SIZE)
                view.show()
            else:
                settings.set("theme", key)
                view = app.window
            wait(1.8)
            if view is not app.window:
                view.dwell = 0.0               # as when a game has just been chosen: what moves behind it can be seen
                wait(0.6)
            out = THEMES / key / theme["preview"]
            view.grab().toImage().scaled(*KEPT, Qt.AspectRatioMode.IgnoreAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation).save(str(out), "JPEG", 88)
            print(f"  {out.relative_to(REPO)}  {out.stat().st_size // 1024} KiB")
            if view is not app.window:
                view.close()
        sys.stdout.flush()
    finally:
        shutil.rmtree(home, ignore_errors=True)
    os._exit(0)                                # Playrax has threads that would wait for a window


def main() -> int:
    if sys.argv[1:2] == ["--these"]:
        shoot(sys.argv[2:])
    keys = sys.argv[1:] or sorted(p.parent.name for p in THEMES.glob("*/theme.json"))
    # A few Playraxes at once: most of the time is spent waiting for a picture to have faded in.
    many = max(1, min(6, (os.cpu_count() or 2) // 2))
    hands = [keys[i::many] for i in range(many)]
    running = [subprocess.Popen([sys.executable, __file__, "--these", *some], stderr=subprocess.DEVNULL)
               for some in hands if some]
    return max(p.wait() for p in running)


if __name__ == "__main__":
    raise SystemExit(main())
