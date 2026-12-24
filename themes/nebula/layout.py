"""GOG Galaxy's window: a see-through column of views and bookmarks, a large heading, and covers shoulder to shoulder."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter
from PySide6.QtWidgets import QSlider, QWidget

from playrax.api import theme
from playrax.api.layout import (Covers, Look, Painted, Press, Search, Section, across, breadth, column, host, last_played, panel, played, row, sign, swap,
                                tr, write)

INK, SOFT, FAINT, PINK, VIOLET = "#ffffff", "#c3bccd", "#8d859b", "#c06bff", "#7a3ff2"
ORDER = {"name": "sort_name", "recent": "sort_recent", "playtime": "sort_playtime"}


def build(window, parent):
    return Nebula(host(window), parent)


class Nebula(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h, self.view, self.size = h, "all", 168
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(32, 4, 32, 30))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(lambda _what, game: h.play(game))
        home = QWidget()
        column(self.header(), (self.wall, 1), parent=home)
        h.set_home(home)
        self.shelves = list(h.app.library.collections())
        self.left = self.side()
        self.line = row((self.left, 0), (h.page_area, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        self.fill()

    def paintEvent(self, _):
        theme.paint_backdrop(QPainter(self), self)

    def redraw(self) -> None:
        for child in self.findChildren(Press):
            child.update()

    def views(self) -> list[tuple[str, str, str]]:
        return [("all", "grid", tr("gui_all_games")), ("ready", "check", tr("gui_installed_word")), ("recent", "clock", tr("sort_recent")),
                ("favorites", "star", tr("gui_favorites"))]

    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: (p.fillRect(r, QColor(12, 9, 18, 120)), p.fillRect(QRectF(r.right() - 1, 0, 1, r.height()), QColor(255, 255, 255, 14))), width=256)

        def place(icon, words, run, on=None, small=False):
            def paint(p, r, b):
                if b.on:
                    p.fillRect(r, across(r, QColor(192, 107, 255, 70), QColor(192, 107, 255, 8)))
                    p.fillRect(QRectF(0, 0, 3, r.height()), QColor(PINK))
                elif b.near:
                    p.fillRect(r, QColor(255, 255, 255, 14))
                ink = INK if b.on or b.near else SOFT
                sign(p, icon, QPointF(32, r.center().y()), 17, ink, 1.8)
                write(p, r.adjusted(54, 0, -12, 0), words, 13 if small else 14, ink, bold=600 if b.on else 500)
            return Press(paint, run, height=32 if small else 38, on=on)

        def caption(words):
            return Painted(lambda p, r: write(p, r.adjusted(22, 12, 0, 0), words.upper(), 11, FAINT, bold=600, spacing=1.2), height=40)

        def mark(p, r):
            ring = QPointF(38, r.center().y())
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(across(QRectF(18, 0, 40, 1), PINK, VIOLET))
            p.drawEllipse(ring, 20, 20)
            sign(p, "gamepad", ring, 23, INK, 2.0)
            write(p, QRectF(70, 0, 160, r.height()), "Playrax", 18, INK, bold=600)
        search = Search(h, "QLineEdit{background:rgba(255,255,255,0.08);border:none;border-radius:4px;color:#fff;padding:0 10px 0 36px;font-size:13px;min-height:34px;}"
                           "QLineEdit:focus{background:rgba(255,255,255,0.14);}", icon_at=12)
        search.textEdited.connect(lambda _t: h.show_home())
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        have = lambda name: [place(*entries[name])] if name in entries else []            # noqa: E731
        shelves = [place("folder", name, lambda name=name: self.show_view("+" + name), lambda name=name: self.showing("+" + name), True) for name in self.shelves]

        def gear(p, r, b):
            sign(p, "gear", r.center(), 20, INK if b.near else SOFT)
        foot = row(16, Press(gear, entries["settings"][2], width=36, height=36, tip=tr("gui_settings")), 4)
        if "add" in entries:
            def plus(p, r, b):
                panel(p, r, QColor(255, 255, 255, 34 if b.near else 18), 4)
                write(p, r.adjusted(34, 0, 0, 0), entries["add"][1], 13, INK, bold=500)
                sign(p, "plus", QPointF(18, r.center().y()), 14, INK, 2.4)
            foot.addWidget(Press(plus, entries["add"][2], height=36), 1)
        foot.addSpacing(16)
        column(Painted(mark, height=70), row(16, (search, 1), 16), 6, caption(tr("gui_library_label")),
               *(place(icon, words, lambda key=key: self.show_view(key), lambda key=key: self.showing(key)) for key, icon, words in self.views()),
               *([caption(tr("gui_collections")), *shelves] if shelves else []), caption(tr("gui_more_word")), *have("store"),
               place("palette", tr("themes_title"), lambda: h.open("theme_store")), *have("console"), *have("logs"),
               *(place(icon, words, run, (lambda n=name: h.looking_at == n[5:]) if name.startswith("page:") else None)
                 for name, icon, words, run in h.extension_entries()), None, foot, 16, parent=box)
        return box

    def showing(self, key: str) -> bool:
        return self.view == key and self.h.looking_at in ("home", "game")

    def show_view(self, key: str) -> None:
        self.view = key
        self.h.show_home()
        self.fill()

    def header(self) -> QWidget:
        h = self.h

        def title(p, r):
            words = next((w for k, _i, w in self.views() if k == self.view), self.view[1:])
            x = write(p, r, words, 30, INK, bold=300) + 14
            write(p, r.adjusted(x, 8, 0, 0), str(sum(len(s.games) for s in self.wall.sections)), 16, FAINT)
        self.title = Painted(title, height=52)

        def tool(icon, tip, run):
            def paint(p, r, b):
                if b.near:
                    panel(p, r, QColor(255, 255, 255, 24), 4)
                sign(p, icon, r.center(), 18, INK if b.near else SOFT, 1.8)
            button = Press(paint, None, width=38, height=36, tip=tip)
            button.clicked.connect(lambda _=False: run(button))
            return button
        size = QSlider(Qt.Orientation.Horizontal)
        size.setRange(110, 260)
        size.setValue(self.size)
        size.setFixedWidth(120)
        size.setToolTip(tr("gui_size_word"))
        size.valueChanged.connect(self.resize_covers)
        bar = QWidget()
        bar.setFixedHeight(96)
        line = row(32, (self.title, 1), size, 12, tool("sort", tr("sort_title"), lambda b: h.menu(b, [(("✓  " if h.sort == k else "     ") + tr(w), lambda k=k: h.set_sort(k)) for k, w in ORDER.items()])),
                   tool("filter", tr("gui_filter_panel_title"), lambda _b: h.toggle_filters()), 10)
        h.dock_notices(line)
        line.addSpacing(24)
        column(None, line, None, parent=bar)
        return bar

    def resize_covers(self, size: int) -> None:
        self.size = size
        self.fill()

    def fill(self, *_args) -> None:
        h, games = self.h, self.h.visible()
        shelves = list(h.app.library.collections())
        if shelves != self.shelves:                      # one more, one less, or another name for it
            self.shelves = shelves
            self.left = swap(self.line, self.left, self.side())
            if self.view[:1] == "+" and self.view[1:] not in shelves:
                self.view = "all"
        look = Look(width=self.size, ratio=1.42, gap=(12, 12), radius=3, grey=False, grow=0.0)
        if self.view == "recent":
            games = sorted((g for g in games if h.last_played(g)), key=h.last_played, reverse=True)
        elif self.view == "favorites":
            games = [g for g in games if h.is_favorite(g)]
        elif self.view == "ready":
            games = [g for g in games if self.wall.state(g) not in ("install", "missing")]
        elif self.view.startswith("+"):
            games = h.collections().get(self.view[1:], [])
        self.wall.show_sections([Section("", games, look, heading=0)])
        self.title.update()
        self.redraw()

    def heading(self, p, r, section, _n, _wall) -> None:
        write(p, r, section.title, 16, SOFT, bold=500)

    def card(self, c) -> None:
        p, box = c.p, c.box
        if c.state in ("install", "missing") and c.near < 1:
            p.fillRect(box, QColor(20, 14, 30, round(96 * (1 - c.near))))
        if c.near <= 0:
            return
        p.setOpacity(c.near)
        g = QLinearGradient(box.topLeft(), box.bottomLeft())
        g.setColorAt(0.30, QColor(20, 12, 32, 0))
        g.setColorAt(1.0, QColor(20, 12, 32, 244))
        p.fillRect(box, g)
        write(p, QRectF(box.left() + 12, box.bottom() - 74, box.width() - 24, 20), c.game.name, 14, INK, bold=600)
        write(p, QRectF(box.left() + 12, box.bottom() - 54, box.width() - 24, 16), f"{played(c.game)}  ·  {last_played(self.h, c.game)}", 11, SOFT)
        go = QRectF(box.left() + 12, box.bottom() - 34, min(box.width() - 24, breadth(self.h.action_text(c.game), 12, 600) + 40), 24)
        panel(p, go, across(go, "#d08bff" if c.over(go) else PINK, VIOLET), 3)
        sign(p, "stop" if c.state == "stop" else "download" if c.state == "install" else "play", QPointF(go.left() + 14, go.center().y()), 12, INK, 2.6)
        write(p, go.adjusted(26, 0, 0, 0), self.h.action_text(c.game), 12, INK, bold=600)
        c.hot("play", go)
        panel(p, box.adjusted(1, 1, -1, -1), QColor(0, 0, 0, 0), 3, QColor(PINK), 2)
        p.setOpacity(1)
