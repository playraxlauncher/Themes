"""Open Playrax with one theme's window and use all of it. Prints what it found as JSON.

    python3 tests/drive.py vapour
    python3 tests/drive.py ~/somewhere/my-theme

``tests/test_themes.py`` runs this for every theme with a ``layout.py``. Nothing appears on the screen and nothing of
yours is touched.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GAMES = ("hytale", "luanti", "mindustry", "minecraft_java", "osu", "vintage_story", "neverness_to_everness")


def drive(theme: str, home: str) -> dict:
    folder = (REPO / "themes" / theme) if "/" not in theme else Path(theme).expanduser().resolve()
    key = folder.name
    os.environ.update(PLAYRAX_HOME=home, XDG_CACHE_HOME=f"{home}/.cache", QT_QPA_PLATFORM="offscreen",
                      DBUS_SESSION_BUS_ADDRESS=f"unix:path={home}/no-bus", PLAYRAX_SILENT="1", PLAYRAX_PADS="0")
    sys.path.insert(0, str(REPO.parent / "Playrax" / "src"))
    from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    qapp = QApplication([])
    from playrax.core import paths, steam
    paths.ensure_dirs()
    steam.installed_apps = lambda **_: []
    for name in GAMES:
        (paths.EXTENSIONS_DIR / name).symlink_to(REPO.parent / "Extensions" / "extensions" / name)
    (paths.THEMES_DIR / key).symlink_to(folder)
    import logging
    problems: list[str] = []

    class Listen(logging.Handler):
        def emit(self, record):
            if record.levelno >= logging.ERROR or "failed in" in record.getMessage() or "drew nothing" in record.getMessage():
                tail = f" – {record.exc_info[1]!r}" if record.exc_info and record.exc_info[1] else ""
                said = record.getMessage()                                   # of a traceback the end is what matters
                problems.append(f"{record.name}: {said if len(said) < 900 else said[:120] + ' … ' + said[-760:]}{tail}")
    from playrax.app import PlayraxApp
    from playrax.core.settings import settings
    from playrax.ui import shell_host
    from playrax.ui.layout_kit import Covers, Go, Press, Search
    app = PlayraxApp(qapp, start_hidden=False)
    logging.getLogger().addHandler(Listen())
    sys.excepthook = lambda kind, exc, _tb: problems.append(f"uncaught: {exc!r}")
    for name in GAMES:
        app.extensions.enable(name)

    def wait(seconds: float = 0.05) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            qapp.processEvents()
            qapp.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)  # or nothing that goes is ever really gone
            time.sleep(0.002)

    # What would open a dialog or a menu, or start a game, is written down.
    asked: list[str] = []
    host_type = shell_host.ShellHost
    opens = host_type.open
    host_type.open = lambda _self, what, *_a, **_k: asked.append(f"open {what}")
    host_type.play = lambda _self, game=None: asked.append("play")
    host_type.game_menu = lambda _self, game, _pos, **_k: asked.append("game_menu")
    menus: list = []

    def menu(_self, _at, entries, **_more):
        asked.append("menu")
        menus.append(list(entries))
    host_type.menu = host_type.menu_at = menu
    app.request_quit = lambda *_: asked.append("quit")

    window = app.window
    window.resize(1500, 920)
    window.show()
    app.refresh_library()
    wait(0.4)
    library = app.library
    games = library.games()
    with library.last_played_store.edit() as saved:
        for n, game in enumerate(games[:5]):
            saved[game.name] = time.time() - n * 86400 - 60
    library.set_favorite(games[1], True)
    app.refresh_library()
    settings.set("theme", key)
    wait(0.6)
    shell = window._shell_widget
    found = {"shell": window._shell_id, "games": len(games)}
    if shell is None:
        return {**found, "problems": [*problems, "the window was not drawn"]}

    def shown(kind) -> list:
        return [w for w in window._shell_widget.findChildren(kind) if w.isVisible()]

    def covers():
        return max(shown(Covers), key=lambda w: w.height(), default=None)

    host = shell_host.host_for(window)
    host.show_home()
    wait(0.4)
    # Settings can be seen, and pressing something opens it.
    everything = shown(Press)
    found["buttons"] = len(everything)
    for size in ((1500, 920), (1000, 640), (1900, 1040)):
        window.resize(*size)
        wait(0.15)
    for button in list(everything):
        host.show_home()
        wait(0.01)
        if button.isVisible():
            button.click()
            wait(0.02)
    for entry in [e for m in menus for e in m if e is not None]:
        entry[1]()
        wait(0.01)
    found["settings"] = "open settings" in asked
    # As it was, with none of all that pressed.
    settings.set("sort_mode", "name")
    if window.filter_panel.isVisible():
        host.toggle_filters()
    settings.set("hidden_buttons", ["logs"])
    settings.set("hidden_buttons", [])
    wait(0.2)

    # The covers: point at one, press it, press everything painted on it and the headings, and use the keys.
    host.show_home()
    wait(0.2)
    wall = covers()
    if wall is None:
        problems.append("there are no covers on its home page")
    else:
        found["cards"] = len({c[2].id for c in wall._cells})
        port = wall.viewport()
        box = wall._cells[0][0]
        middle = QPoint(round(box.center().x()), round(min(box.center().y(), port.height() - 20)))
        QTest.mouseMove(port, middle)
        wait(0.4)
        for area, name, _game in list(wall._hot):
            QTest.mouseClick(port, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, area.center().toPoint())
            wait(0.03)
            host.show_home()
        wait(0.05)
        if (wall := covers()) is not None:
            port = wall.viewport()
            before = len(asked)
            at = QPointF(wall._cells[0][0].center()).toPoint()
            QTest.mouseClick(port, Qt.MouseButton.RightButton, Qt.KeyboardModifier.NoModifier, at)
            found["menu_on_cover"] = "game_menu" in asked[before:]
            for k in (Qt.Key.Key_Right, Qt.Key.Key_Down, Qt.Key.Key_Left, Qt.Key.Key_Up, Qt.Key.Key_Return, Qt.Key.Key_Space):
                QTest.keyClick(wall, k)
                wait(0.02)
        found["played"] = "play" in asked
    # Every game's page, twice: the second must not have the first one's things on it.
    for game in [*games, games[0]]:
        host.open_game(game)
        wait(0.05)
    found["go"] = [g.words for g in shown(Go)]
    host.show_details("")
    wait(0.05)
    host.show_home()
    # The search, and with nothing found.
    box_ = next(iter(shown(Search)), None)
    found["search"] = box_ is not None
    if box_ is not None:
        for text, count in (("hyta", 1), ("zzzz", 0), ("", len(games))):
            box_.setFocus()
            box_.clear()
            QTest.keyClicks(box_, text)
            wait(0.1)
            if len(host.visible()) != count:
                problems.append(f"searching {text!r} finds {len(host.visible())} and not {count}")
            window.grab()
    # A collection, a favourite and a hidden button that come and go.
    library.create_collection("Night")
    library.set_in_collection(games[0], "Night", True)
    library.set_favorite(games[2], True)
    app.refresh_library()
    wait(0.15)
    window.grab()
    library.delete_collection("Night")
    app.refresh_library()
    wait(0.1)
    settings.set("hidden_buttons", ["store", "logs", "console", "add"])
    wait(0.3)
    window.grab()
    settings.set("hidden_buttons", [])
    wait(0.2)
    app.extensions.disable("hytale")
    app.refresh_library()
    wait(0.2)
    window.grab()
    # The store and Settings are pages in it: one way to the store, and out of it again to what was there.
    found["ways"] = sorted({a for a in asked if "store" in a})
    host_type.open = opens
    host.show_home()
    before = window.stack.currentWidget()
    for what, key in (("store", "store"), ("settings", "settings"), ("logs", "logs")):
        host.open(what)
        wait(0.15)
        place = window.place
        if host.looking_at != key or place is None or not place.isVisible():
            problems.append(f"{what} is not to be seen in it")
        elif place.width() < 560:
            problems.append(f"{what} has only {place.width()} pixels")
        window.grab()
    for _ in range(3):
        host.go_back()
    wait(0.1)
    if window.stack.currentWidget() is not before or host.at_place:
        problems.append("the way back from the store does not lead back")
    # And back: Playrax's own window has everything it had, and nothing of this one goes on listening.
    settings.set("theme", "obsidian")
    wait(0.3)
    app.notices.changed.emit()
    app.extensions.emit("page_changed", "")
    wait(0.05)
    window.grab()
    found["stock"] = (window._shell_id == "" and window.library_panel.isVisible() and window.game_view.isVisible()
                      and window.splitter.count() == 2 and window.notices.isVisible() and window.isAncestorOf(window.notices))      # the bell: in its corner or in the bar
    return {**found, "problems": sorted(set(problems))}


if __name__ == "__main__":
    place = tempfile.mkdtemp(prefix="playrax-drive-")
    try:
        answer = drive(sys.argv[1], place)
    finally:
        shutil.rmtree(place, ignore_errors=True)
    print(json.dumps(answer), flush=True)
    os._exit(0)                                # Playrax has threads that would wait for a window
