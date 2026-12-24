"""Steam's window: the big words along the top, the list down the side, shelves in the middle and a bar along the foot."""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QCursor, QPainterPath
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (LEFT, MIDDLE, Covers, Look, Painted, Press, Search, Section, across, breadth, column, host, last_played, panel,
                                played, row, sign, tr, write)

INK, SOFT, FAINT, BLUE = "#dcdedf", "#b8bcbf", "#8b929a", "#1a9fff"
ORDER = {"name": "sort_name", "recent": "sort_recent", "playtime": "sort_playtime"}


def build(window, parent):
    return Vapour(host(window), parent)


class Vapour(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h = h
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(28, 18, 28, 30), back=self.wall_back)
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        h.set_home(self.wall)
        column(self.top(), (row((self.side(), 0), (h.page_area, 1)), 1), self.foot(), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.update_all(), until=self)
        h.on("game_stopped", lambda *_: self.fill(), until=self)
        self.fill()

    def update_all(self) -> None:
        for child in self.findChildren(Press):
            child.update()

    # ── along the top ──
    def top(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, box: p.fillRect(box, across(box, "#171d25", "#1f2937", down=True)), height=84)

        def menu(words, entries):
            def paint(p, box, b):
                write(p, box, words, 12, "#ffffff" if b.near else FAINT, align=MIDDLE)
            button = Press(paint, None, width=round(breadth(words, 12)) + 18, height=24)
            button.clicked.connect(lambda _=False: h.menu(button, entries()))
            return button
        entries = {name: (words, run) for name, _icon, words, run in h.entries()}
        some = lambda *names: [entries[n] for n in names if n in entries]        # noqa: E731
        first = row(12, menu("Playrax", lambda: [*some("settings", "logs"), None, (tr("tray_quit"), h.app.request_quit)]),
                    menu(tr("menu_view"), lambda: [(tr("gui_library_label"), h.show_home), *some("console"), (tr("library_refresh_button"), h.app.look_again)]),
                    menu(tr("gui_games_word"), lambda: some("add", "store")),
                    menu(tr("settings_extensions"), lambda: [(w, r) for _n, _i, w, r in h.extension_entries()] or some("store")), None, 12)

        def word(words, run, on):
            def paint(p, box, b):
                write(p, box.adjusted(0, 0, 0, -6), words, 19, BLUE if b.on else "#ffffff" if b.near else INK, bold=500, align=MIDDLE)
                if b.on:
                    p.fillRect(QRectF(box.left() + 9, box.bottom() - 9, box.width() - 18, 3), QColor(BLUE))
            return Press(paint, run, width=round(breadth(words, 19, 500)) + 24, height=48, on=on)

        def arrow(name, run, live):
            return Press(lambda p, box, b: sign(p, name, box.center(), 20, INK if live() else "#4b5561", 2.4), run, width=30, height=48)
        words = [arrow("chevron_left", h.show_home, lambda: not h.at_home), arrow("chevron_right", lambda: h.at_home and h.open_game(h.selected()), lambda: h.at_home), 8]
        if "store" in entries:
            words.append(word(tr("gui_store_word").upper(), entries["store"][1], None))
        words.append(word(tr("gui_library_label").upper(), h.show_home, lambda: h.looking_at in ("home", "game")))
        words.append(word(tr("themes_title").upper(), lambda: h.open("theme_store"), None))
        if "console" in entries:
            words.append(word(tr("gui_console_mode").upper(), entries["console"][1], None))
        gear = Press(lambda p, box, b: sign(p, "gear", box.center(), 18, "#ffffff" if b.near else SOFT), entries["settings"][1], width=34, height=40,
                     tip=tr("gui_settings"))
        second = row(10, *words, None, gear, 6)
        h.dock_notices(second)
        second.addSpacing(14)
        column(4, first, second, 8, parent=bar)
        return bar

    # ── down the side ──
    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: (p.fillRect(r, QColor("#24282f")), p.fillRect(QRectF(r.right() - 1, 0, 1, r.height()), QColor("#14171c"))), width=286)

        def home(p, r, b):
            on = h.at_home
            panel(p, r, across(r, "#5c6472", "#474e5a") if on else QColor("#3d4450" if b.near else "#2f343d"), 2)
            sign(p, "home", QPointF(20, r.center().y()), 17, "#ffffff", 2.0)
            write(p, r.adjusted(38, 0, 0, 0), tr("gui_home_word").upper(), 13, "#ffffff", bold=500, spacing=1.5)

        def small(name, run, tip):
            def paint(p, r, b):
                panel(p, r, QColor("#4a515e" if b.near else "#363b45"), 2)
                sign(p, name, r.center(), 15, INK)
            return Press(paint, run, width=34, height=34, tip=tip)
        search = Search(h, "QLineEdit{background:#363b45;border:none;border-radius:2px;color:#dcdedf;padding:0 8px 0 32px;font-size:13px;min-height:32px;}", icon_at=10)

        def games(p, r, b):
            panel(p, r, QColor("#363b45" if not b.near else "#414754"), 2)
            write(p, r.adjusted(12, 0, 0, 0), tr("gui_games_word").upper(), 12, INK, bold=600, spacing=0.6)
            sign(p, "chevron_down", QPointF(r.right() - 16, r.center().y()), 13, SOFT, 2.2)
        kinds = Press(games, None, height=30)
        kinds.clicked.connect(lambda _=False: h.menu(kinds, self.orders()))
        view = h.library_view
        column(8, row(8, (Press(home, h.show_home, height=34), 1), 6, small("grid", h.show_home, tr("gui_library_label")), 8), 6,
               row(8, (search, 1), 6, small("sliders", h.toggle_filters, tr("gui_filter_panel_title")), 8), 6, row(8, (kinds, 1), 8), 4, (view, 1), parent=box)
        view.show()
        return box

    def orders(self) -> list:
        return [(("✓  " if self.h.sort == key else "     ") + tr(words), lambda key=key: self.h.set_sort(key)) for key, words in ORDER.items()]

    # ── along the foot ──
    def foot(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: (p.fillRect(r, QColor("#171d25")), p.fillRect(QRectF(0, 0, r.width(), 1), QColor("#0e1116"))), height=40)
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}

        def link(icon, words, run, align=LEFT):
            wide = round(breadth(words, 11, 600, spacing=0.6)) + 44

            def paint(p, r, b):
                ink = "#ffffff" if b.near else SOFT
                panel(p, QRectF(8, r.center().y() - 8, 16, 16), QColor(0, 0, 0, 0), 2, ink)
                sign(p, icon, QPointF(16, r.center().y()), 11, ink, 2.6)
                write(p, r.adjusted(32, 0, 0, 0), words, 11, ink, bold=600, align=align, spacing=0.6)
            return Press(paint, run, width=wide, height=36)

        def work(p, r):
            busy = h.app.notices.work()
            words = f"{busy[0].title}  {busy[0].percent}%" if busy else tr("notices_none_running")
            write(p, QRectF(0, 5, r.width(), 15), tr("gui_downloads_word").upper(), 11, INK if busy else SOFT, bold=600, align=MIDDLE, spacing=0.6)
            write(p, QRectF(0, 20, r.width(), 14), words, 10, FAINT, align=MIDDLE)
            if busy:
                p.fillRect(QRectF(r.width() / 2 - 90, 36, 180, 2), QColor("#3d4450"))
                p.fillRect(QRectF(r.width() / 2 - 90, 36, 180 * max(0.0, busy[0].fraction), 2), QColor(BLUE))
        middle = Painted(work, height=40)
        h.app.notices.changed.connect(middle.update)
        left = link("plus", tr("gui_add_game").upper(), entries["add"][2]) if "add" in entries else Painted(lambda *_: None, width=10)
        last = link("terminal", tr("gui_logs").upper(), entries["logs"][2]) if "logs" in entries else Painted(lambda *_: None, width=10)
        row(8, left, (middle, 1), last, 8, parent=bar)
        return bar

    # ── the shelves ──
    def fill(self, *_args) -> None:
        h = self.h
        games = h.visible()
        shelves = []
        recent = sorted((g for g in games if h.last_played(g)), key=h.last_played, reverse=True)[:14]
        tall = Look(width=158, ratio=1.5, gap=(16, 26), radius=2, grow=0.05)
        shelf = Look(width=158, ratio=1.5, gap=(16, 26), radius=2, row=True, first=2.14, grow=0.03)
        if recent:
            shelves.append(Section(tr("gui_recent_games"), recent, shelf, heading=46))
        for name, some in h.collections().items():
            shelves.append(Section(name, some, Look(width=158, ratio=1.5, gap=(16, 26), radius=2, row=True, grow=0.03), note=str(len(some)), heading=46))
        shelves.append(Section(tr("gui_all_games"), games, tall, note=str(len(games)), heading=76))
        self.wall.show_sections(shelves)

    def wall_back(self, p, r) -> None:
        p.fillRect(r, across(r, "#434a58", "#30363f", "#23272e", down=True))

    def heading(self, p, r, section, n, wall) -> None:
        line = QRectF(r.left(), r.top() + 6, r.width(), 26)
        x = r.left() + write(p, line, section.title.upper(), 14, INK, bold=500, spacing=1.6) + 12
        if section.note:
            x += write(p, line.adjusted(x - r.left(), 0, 0, 0), f"({section.note})", 13, FAINT) + 14
        if not section.look.row:
            y = r.top() + 40
            across_ = write(p, QRectF(r.left(), y, 200, 24), tr("sort_title").upper(), 11, FAINT, spacing=1.0)
            words = tr(ORDER.get(self.h.sort, "sort_name"))
            chip = QRectF(r.left() + across_ + 10, y + 1, breadth(words, 12) + 36, 22)
            panel(p, chip, QColor(255, 255, 255, 48 if chip.contains(wall._pointer) else 30), 2)
            write(p, chip.adjusted(9, 0, 0, 0), words, 12, INK)
            sign(p, "chevron_down", QPointF(chip.right() - 12, chip.center().y()), 11, SOFT, 2.4)
            wall._hot.append((chip, "sort", None))
        else:
            back, on = wall.can_push(n)
            for name, live, x2 in (("chevron_left", back, r.right() - 46), ("chevron_right", on, r.right() - 14)):
                sign(p, name, QPointF(x2, line.center().y()), 20, "#ffffff" if live else "#646c78", 2.2)
                if live:
                    wall._hot.append((QRectF(x2 - 16, line.top() - 3, 32, 32), f"push:{n}:{-1 if name.endswith('left') else 1}", None))
            p.fillRect(QRectF(x, line.center().y(), max(0, r.right() - 80 - x), 1), QColor(255, 255, 255, 26))

    def card(self, c) -> None:
        p, box = c.p, c.box
        if c.near > 0:
            p.fillRect(box, QColor(255, 255, 255, round(18 * c.near)))
        if not c.first:
            if c.near > 0 or c.chosen:
                panel(p, box.adjusted(0.5, 0.5, -0.5, -0.5), QColor(0, 0, 0, 0), 2, QColor(255, 255, 255, 150))
            return
        # The one played last: how long, and the round button to go on with it.
        strip = QRectF(box.left(), box.bottom() - 62, box.width(), 62)
        p.fillRect(strip, QColor(36, 42, 52, 226))
        ring = QPainterPath()
        middle = QPointF(strip.left() + 34, strip.center().y())
        ring.addEllipse(middle, 23, 23)
        running = c.state == "stop"
        zone = QRectF(middle.x() - 23, middle.y() - 23, 46, 46)
        lit = c.over(zone)
        p.fillPath(ring, across(zone, "#4a8df5" if running else "#7be14a" if lit else "#6fd43c", "#2a62c8" if running else "#2f9e1f", down=True))
        sign(p, "stop" if running else "play", middle + QPointF(1, 0), 22, "#ffffff", 2.6)
        c.hot("play", zone)
        write(p, QRectF(strip.left() + 70, strip.top() + 9, strip.width() - 76, 16), tr("gui_playtime").upper(), 11, SOFT, bold=600, spacing=0.8)
        write(p, QRectF(strip.left() + 70, strip.top() + 25, strip.width() - 76, 16), played(c.game), 12, INK)
        write(p, QRectF(strip.left() + 70, strip.top() + 40, strip.width() - 76, 16), last_played(self.h, c.game), 11, FAINT)

    def pressed(self, what: str, game) -> None:
        if what == "play":
            self.h.play(game)
        elif what == "sort":
            self.h.menu_at(QCursor.pos(), self.orders())
        elif what.startswith("push:"):
            _push, n, way = what.split(":")
            self.wall.push(int(n), int(way))
