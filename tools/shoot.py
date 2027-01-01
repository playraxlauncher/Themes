#!/usr/bin/env python3
"""Take each theme's ``preview.jpg``: Playrax itself, with the theme on.

Needs a Playrax checkout next to this one. Nothing appears on the screen and nothing of yours is touched: it runs against an empty data
folder that is deleted afterwards. The games are made up of a name and the artwork Steam shows for it, which is fetched once into
``tools/.art`` and stays out of the repository. Every theme has other games, so that the previews do not all look the same.

    python3 tools/shoot.py                 # all of them
    python3 tools/shoot.py paper arcade    # those
    python3 tools/shoot.py --to /tmp/x obsidian paper     # into another folder, and Playrax's own themes too
"""

from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
THEMES = REPO / "themes"
ART = Path(__file__).resolve().parent / ".art"
#: name: (its number on Steam, who made it, when, what it is, a sentence about it)
GAMES = {
    "Baldur's Gate 3": (1086940, "Larian Studios", 2023, "RPG", "A party-based role-playing game set in the Forgotten Realms."),
    "Celeste": (504230, "Maddy Makes Games", 2018, "Platformer", "Help Madeline climb a mountain and face herself on the way up."),
    "Control": (870780, "Remedy Entertainment", 2019, "Action", "Explore a shifting building that belongs to a secret agency."),
    "Cuphead": (268910, "Studio MDHR", 2017, "Action", "Run and gun against bosses drawn like a 1930s cartoon."),
    "Cyberpunk 2077": (1091500, "CD PROJEKT RED", 2020, "RPG", "An open-world story about a mercenary in Night City."),
    "Dave the Diver": (1868140, "MINTROCKET", 2023, "Adventure", "Dive for fish by day and run a sushi restaurant at night."),
    "Dead Cells": (588650, "Motion Twin", 2018, "Roguelite", "Fight through a castle that changes with every attempt."),
    "Deep Rock Galactic": (548430, "Ghost Ship Games", 2020, "Co-op shooter", "Mine, fight and get out together as a crew of dwarves."),
    "Disco Elysium": (632470, "ZA/UM", 2019, "RPG", "Solve a murder as a detective who remembers nothing."),
    "DOOM Eternal": (782330, "id Software", 2020, "Shooter", "Fast combat against the armies of Hell."),
    "ELDEN RING": (1245620, "FromSoftware", 2022, "Action RPG", "Explore the Lands Between and face its demigods."),
    "Factorio": (427520, "Wube Software", 2020, "Strategy", "Build and automate a factory on an alien planet."),
    "Firewatch": (383870, "Campo Santo", 2016, "Adventure", "A summer as a fire lookout in the Wyoming wilderness."),
    "Hades": (1145360, "Supergiant Games", 2020, "Roguelite", "Fight your way out of the Underworld, again and again."),
    "Hi-Fi RUSH": (1817230, "Tango Gameworks", 2023, "Action", "A brawler in which everything moves to the beat."),
    "Hollow Knight": (367520, "Team Cherry", 2017, "Metroidvania", "Descend into a ruined kingdom of insects."),
    "INSIDE": (304430, "Playdead", 2016, "Puzzle platformer", "A boy is drawn into the centre of a dark project."),
    "No Man's Sky": (275850, "Hello Games", 2016, "Survival", "Explore, trade and build across a whole universe."),
    "Ori and the Will of the Wisps": (1057090, "Moon Studios", 2020, "Platformer", "Cross a dangerous forest in search of Ori's destiny."),
    "Outer Wilds": (753640, "Mobius Digital", 2019, "Exploration", "Explore a solar system that is caught in a time loop."),
    "Portal 2": (620, "Valve", 2011, "Puzzle", "Solve test chambers with a gun that makes portals."),
    "RimWorld": (294100, "Ludeon Studios", 2018, "Simulation", "Look after a colony on a remote world."),
    "Risk of Rain 2": (632360, "Hopoo Games", 2020, "Roguelite", "Survive on an alien planet that gets harder by the minute."),
    "Slay the Spire": (646570, "Mega Crit", 2019, "Card game", "Build a deck and climb the Spire."),
    "Spiritfarer": (972660, "Thunder Lotus Games", 2020, "Management", "Take care of spirits on a ferry before you let them go."),
    "Stardew Valley": (413150, "ConcernedApe", 2016, "Farming", "Take over your grandfather's old farm."),
    "Subnautica": (264710, "Unknown Worlds", 2018, "Survival", "Survive in the ocean of an alien planet."),
    "Terraria": (105600, "Re-Logic", 2011, "Sandbox", "Dig, fight, explore and build."),
    "The Witcher 3: Wild Hunt": (292030, "CD PROJEKT RED", 2015, "RPG", "Search for Ciri in a war-torn open world."),
    "Vampire Survivors": (1794680, "poncle", 2022, "Action", "Survive the night against thousands of monsters."),
}
#: The theme's game, where the one it would get by its place in the alphabet does not suit its colours.
SHOWN = {"obsidian": "Hades"}
SIZE, KEPT = (1600, 990), (1280, 792)
#: How many games are in each library.
MANY = 14


def chosen_for(key: str) -> tuple[str, list[str]]:
    """The game a theme is shown with, and all that are in its library. The same ones every time."""
    keys = sorted(p.parent.name for p in THEMES.glob("*/theme.json"))
    names = list(GAMES)
    # Steps of seven, so that themes next to each other in the store have games that are far apart.
    main = SHOWN.get(key) or names[(keys.index(key) * 7 + 3) % len(names) if key in keys else 0]
    others = random.Random(key).sample([n for n in names if n != main], MANY - 1)
    return main, [main, *others]


def fetch_art() -> None:
    """What is not there yet of every game's pictures, and an icon cut out of its cover."""
    import urllib.request
    from PIL import Image
    ART.mkdir(exist_ok=True)
    for name, (number, *_rest) in GAMES.items():
        for ours, theirs in (("hero.jpg", "library_hero.jpg"), ("cover.jpg", "library_600x900.jpg"), ("logo.png", "logo.png")):
            file = ART / f"{number}-{ours}"
            if not file.is_file():
                asked = urllib.request.Request(f"https://cdn.cloudflare.steamstatic.com/steam/apps/{number}/{theirs}", headers={"User-Agent": "Playrax theme previews"})
                with urllib.request.urlopen(asked, timeout=30) as said:
                    file.write_bytes(said.read())
        if not (icon := ART / f"{number}-icon.png").is_file():
            with Image.open(ART / f"{number}-cover.jpg") as cover:
                cover.convert("RGB").crop((60, 130, 540, 610)).resize((128, 128)).save(icon)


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
    game = games[chosen_for(key)[0]]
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


def shoot(key: str, to: Path | None) -> None:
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
        ours = (THEMES / key / "theme.json").is_file()
        if ours:
            (paths.THEMES_DIR / key).symlink_to(THEMES / key)
        from playrax.app import PlayraxApp
        from playrax.core.settings import settings
        from playrax.ui.console_mode import ConsoleMode
        from playrax.core import artwork, metadata
        settings.set("setup_done", True)
        settings.set("fetch_metadata", False)
        settings.set("fetch_artwork", False)
        app = PlayraxApp(qapp, start_hidden=False)
        main, names = chosen_for(key)
        for n, name in enumerate(names):
            number, maker, year, genre, about = GAMES[name]
            game = app.library.add_playrax_game(name, {"exe": "/usr/bin/true", "platform": "linux"})
            artwork.set_override(game, {f"{kind}_local": str(ART / f"{number}-{kind}.{end}") for kind, end in (("hero", "jpg"), ("cover", "jpg"), ("logo", "png"), ("icon", "png"))})
            with metadata.metadata_store.edit() as said:
                said[game.meta_key] = {"description": about, "genres": [genre], "developers": [maker], "publishers": [maker], "release_year": year,
                                       "game_modes": ["Single player"], "fetched": time.time()}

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
        by_name = {g.name: g for g in app.library.games()}
        for name in names[1:3]:
            app.library.set_favorite(by_name[name], True)
        with app.library.last_played_store.edit() as played:
            for n, name in enumerate(names[:6]):
                played[name] = time.time() - n * 2.3 * 86400 - 5400
        from playrax.core import playtime
        for name in names:
            playtime.set_playrax_seconds(name, random.Random(name).randint(3, 90) * 3600 + 1500)
        app.library.create_collection("With friends")
        for game in app.library.games()[1:6]:
            app.library.set_in_collection(game, "With friends", True)
        app.refresh_library()
        theme = json.loads((THEMES / key / "theme.json").read_text(encoding="utf-8")) if ours else {"preview": f"{key}.jpg"}
        out = to / f"{key}.jpg" if to else THEMES / key / theme["preview"]
        if theme.get("kind") == "menu":
            picture = a_menu(app, key, wait).scaled(1280, 720, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        else:
            app.window.select_game(by_name[main].id)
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
            picture = view.grab().toImage().scaled(*KEPT, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        picture.save(str(out), "JPEG", 88)
        print(f"  {out.name if to else out.relative_to(REPO)}  {main}  {out.stat().st_size // 1024} KiB")
        sys.stdout.flush()
    finally:
        shutil.rmtree(home, ignore_errors=True)
    os._exit(0)                                # Playrax has threads that would wait for a window


def main() -> int:
    args, to = sys.argv[1:], None
    if args[:1] == ["--to"]:
        to, args = Path(args[1]).resolve(), args[2:]
    if args[:1] == ["--this"]:
        shoot(args[1], to)
    fetch_art()
    keys = args or sorted(p.parent.name for p in THEMES.glob("*/theme.json"))
    # A few Playraxes at once: most of the time is spent waiting for a picture to have faded in.
    from concurrent.futures import ThreadPoolExecutor

    def one(key: str) -> int:
        return subprocess.run([sys.executable, __file__, *(["--to", str(to)] if to else []), "--this", key], stderr=subprocess.DEVNULL, timeout=120).returncode
    with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) // 2))) as pool:
        done = dict(zip(keys, pool.map(one, keys)))
    if wrong := [key for key, code in done.items() if code]:
        print("these did not work:", ", ".join(wrong))
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
