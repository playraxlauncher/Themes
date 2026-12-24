"""The Epic Games Launcher's window: a dark column with a few places in it, the library in tall cards, and filters down the right."""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QCursor
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (MIDDLE, Covers, Look, Painted, Press, Search, Section, breadth, column, host, panel, row, sign, tr, write)

BACK, SIDE, RAISED, HOVER, LINE = "#101014", "#101014", "#202024", "#2e2e33", "#26262b"
INK, SOFT, BLUE = "#ffffff", "#a5a5ab", "#26bbff"
ORDER = {"name": "sort_name", "recent": "sort_recent", "playtime": "sort_playtime"}


def build(window, parent):
    return Monolith(host(window), parent)


class Monolith(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h = h
        self.tab = "all"
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(36, 4, 28, 28), back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        home = Painted(lambda p, r: p.fillRect(r, QColor(BACK)))
        column(self.header(), (row((self.wall, 1), 22, (self.filters(), 0)), 1), parent=home)
        h.set_home(home)
        row((self.side(), 0), (h.page_area, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        h.watch(lambda _id: self.redraw(), until=self)
        self.fill()

    def redraw(self) -> None:
        for child in self.findChildren(Press):
            child.update()

    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: (p.fillRect(r, QColor(SIDE)), p.fillRect(QRectF(r.right() - 1, 0, 1, r.height()), QColor(LINE))), width=232)

        def place(icon, words, run, on=None):
            def paint(p, r, b):
                inner = r.adjusted(12, 2, -12, -2)
                if b.on or b.near:
                    panel(p, inner, QColor(HOVER if b.on else "#1c1c20"), 8)
                ink = INK if b.on or b.near else "#d2d2d6"
                sign(p, icon, QPointF(inner.left() + 24, r.center().y()), 21, ink, 1.8)
                write(p, inner.adjusted(48, 0, -8, 0), words, 15, ink, bold=600 if b.on else 500)
            return Press(paint, run, height=48, on=on)

        def mark(p, r):
            shield = QRectF(28, 22, 34, 40)
            panel(p, shield, QColor(INK), 6)
            sign(p, "gamepad", shield.center(), 25, BACK, 2.2)
            write(p, QRectF(74, 22, 150, 40), "Playrax", 19, INK, bold=700)
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        have = lambda name, icon=None, words=None: [place(icon or entries[name][0], words or entries[name][1], entries[name][2])] if name in entries else []   # noqa: E731
        column(Painted(mark, height=92), *have("store", "bag", tr("gui_store_word")),
               place("grid", tr("gui_library_label"), h.show_home, lambda: h.looking_at in ("home", "game", "details")),
               place("palette", tr("themes_title"), lambda: h.open("theme_store")), *have("console"),
               *(place(icon, words, run, (lambda n=name: h.looking_at == n[5:]) if name.startswith("page:") else None)
                 for name, icon, words, run in h.extension_entries()), None, *have("add"), *have("logs"),
               place("gear", tr("gui_settings"), entries["settings"][2]), 14, parent=box)
        return box

    def header(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: (p.fillRect(r, QColor(BACK)), p.fillRect(QRectF(36, r.bottom() - 57, r.width() - 64, 1), QColor(LINE))), height=218)
        search = Search(h, f"QLineEdit{{background:{RAISED};border:none;border-radius:20px;color:{INK};padding:0 16px 0 44px;font-size:14px;min-height:40px;}}"
                           f"QLineEdit:hover{{background:{HOVER};}}", icon_at=17, icon_size=15)
        search.setFixedWidth(300)
        title = Painted(lambda p, r: write(p, r, tr("gui_library_label"), 32, INK, bold=800), height=48)

        def tab(key, words):
            def paint(p, r, b):
                write(p, r.adjusted(0, 0, 0, -6), words, 16, INK if b.on or b.near else SOFT, bold=600 if b.on else 500, align=MIDDLE)
                if b.on:
                    panel(p, QRectF(r.left() + 10, r.bottom() - 4, r.width() - 20, 3), QColor(INK), 1.5)
            return Press(paint, lambda: self.show_tab(key), width=round(breadth(words, 16, 600)) + 28, height=44, on=lambda: self.tab == key)

        def order(p, r, b):
            x = write(p, r, tr("sort_title") + ":", 14, SOFT) + 6
            x += write(p, r.adjusted(x, 0, 0, 0), tr(ORDER.get(h.sort, "sort_name")), 14, INK, bold=600) + 14
            sign(p, "chevron_down", QPointF(x, r.center().y()), 14, INK, 2.2)
        sort = Press(order, None, width=280, height=36)
        sort.clicked.connect(lambda _=False: h.menu(sort, [(tr(w), lambda k=k: h.set_sort(k)) for k, w in ORDER.items()]))
        first = row(36, search, None)
        h.dock_notices(first)
        first.addSpacing(28)
        column(18, first, 16, row(36, (title, 1)), 6,
               row(26, tab("all", tr("gui_games_word")), tab("favorites", tr("gui_favorites")), tab("collections", tr("gui_collections")), None), 12,
               row(36, sort, None), 8, parent=bar)
        return bar

    def filters(self) -> QWidget:
        """The column on the right. What is ticked in it is what is shown."""
        h = self.h
        self.only: set[str] = set()
        box = Painted(lambda p, r: p.fillRect(r, QColor(BACK)), width=250)

        def head(p, r):
            write(p, r, tr("gui_filter_word"), 16, INK, bold=700)
            p.fillRect(QRectF(0, r.bottom() - 1, r.width() - 24, 1), QColor(LINE))

        def tick(key, words):
            def paint(p, r, b):
                on = key in self.only
                panel(p, QRectF(0, r.center().y() - 9, 18, 18), QColor(BLUE if on else BACK), 4, None if on else QColor("#6a6a72"), 1.5)
                if on:
                    sign(p, "check", QPointF(9, r.center().y()), 14, BACK, 3.0)
                write(p, r.adjusted(30, 0, -20, 0), words, 14, INK if b.near or on else "#d2d2d6")
            return Press(paint, lambda: self.flip(key), height=36)

        def more(p, r, b):
            write(p, r, tr("gui_more_word") + "…", 14, BLUE if b.near else SOFT, bold=600)
        column(4, Painted(head, height=44), 8, tick("ready", tr("gui_installed_word")), tick("install", tr("gui_not_installed_word")),
               tick("running", tr("filter_running_only")), tick("steam", "Steam"), tick("extension", tr("settings_extensions")), 6,
               Press(more, h.toggle_filters, height=34), None, parent=box)
        return box

    def flip(self, key: str) -> None:
        self.only ^= {key}
        self.fill()

    def show_tab(self, key: str) -> None:
        self.tab = key
        self.fill()

    def _passes(self, game) -> bool:
        if not self.only:
            return True
        state = self.wall.state(game)
        is_ = {"install": state in ("install", "missing"), "ready": state not in ("install", "missing"), "running": state == "stop",
               "steam": game.is_steam, "extension": game.is_extension}
        states, places = self.only & {"install", "ready", "running"}, self.only & {"steam", "extension"}
        return (not states or any(is_[k] for k in states)) and (not places or any(is_[k] for k in places))

    def fill(self, *_args) -> None:
        h = self.h
        look = Look(width=176, ratio=4 / 3, gap=(20, 26), radius=8, foot=62)
        games = [g for g in h.visible() if self._passes(g)]
        if self.tab == "favorites":
            sections = [Section("", [g for g in games if h.is_favorite(g)], look, heading=0)]
        elif self.tab == "collections":
            sections = [Section(name, [g for g in some if self._passes(g)], look, heading=46) for name, some in h.collections().items()]
        else:
            sections = [Section("", games, look, heading=0)]
        self.wall.empty = tr("collections_empty") if self.tab == "collections" and not h.app.library.collections() else True
        self.wall.show_sections(sections)
        self.redraw()

    def heading(self, p, r, section, _n, _wall) -> None:
        write(p, r, section.title, 20, INK, bold=700)

    def card(self, c) -> None:
        p, box, foot = c.p, c.box, c.foot
        if c.near > 0:
            p.setOpacity(c.near)
            panel(p, box, QColor(255, 255, 255, 22), 8)
            p.setOpacity(1)
        write(p, QRectF(foot.left(), foot.top() + 9, foot.width(), 22), c.game.name, 15, INK, bold=600)
        line = QRectF(foot.left(), foot.top() + 33, foot.width() - 28, 22)
        icon = {"stop": "stop", "install": "download", "progress": "download", "update": "refresh", "ext_update": "refresh", "missing": "warning"}.get(c.state, "play")
        ink = INK if c.over(line) else SOFT
        sign(p, icon, QPointF(line.left() + 7, line.center().y()), 14, ink, 2.4)
        write(p, line.adjusted(20, 0, 0, 0), self.h.action_text(c.game), 13, ink, bold=500)
        c.hot("play", line)
        dots = QRectF(foot.right() - 28, line.top() - 2, 28, 26)
        if c.over(dots):
            panel(p, dots, QColor(HOVER), 6)
        sign(p, "more", dots.center(), 18, INK, 2.2)
        c.hot("menu", dots)

    def pressed(self, what: str, game) -> None:
        if what == "play":
            self.h.play(game)
        else:
            self.h.game_menu(game, QCursor.pos())
