"""The Epic Games Launcher of October 2026: places along the top, bare covers, and a game beside the list of them."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QLinearGradient
from PySide6.QtWidgets import QStackedWidget, QWidget

from playrax.api.layout import (MIDDLE, RIGHT, Canvas, Covers, Look, MenuLook, Painted, Press, Row, Search, Section, brand, breadth, column, description,
                                details, host, last_played, panel, played, recently, release_year, row, save_state, shelves, sign, size_on_disk, tr, write)

CHROME, BACK, RAISED, HOVER, LINE = "#18181c", "#101014", "#18181c", "#36363c", "#2b2b31"
INK, SOFT, FAINT, BLUE = "#ffffff", "#ababb2", "#7d7d86", "#26bbff"
MENU = MenuLook(back="#202024", line="#37373d", ink="#f5f5f5", soft="#9a9aa2", hover="#34343a", accent=BLUE, on_accent="#101014", radius=10, round_rows=6, tick="box")


def build(window, parent):
    return Monolith(host(window), parent)


def pill(p, r, near, *, on=False) -> None:
    panel(p, r.adjusted(0.5, 0.5, -0.5, -0.5), QColor("#2a2a30" if near or on else "#18181c"), r.height() / 2, QColor("#4b4b53" if near else "#38383f"))


class Monolith(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h, self.tab, self.listed = h, "all", False
        h.menu_look = MENU
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(40, 10, 40, 30), back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        self.shelves = Canvas(h, self.collections_page, back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.work = Canvas(h, self.downloads_page, back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.pages = QStackedWidget()
        for page in (self.wall, self.shelves, self.work):
            self.pages.addWidget(page)
        h.set_home(self.pages)
        self.game = GamePage(h)
        h.set_game_page(self.game)
        frame = Painted(self.frame)
        self.head = self.header()
        column(self.head, (h.page_area, 1), parent=frame, margins=(1, 1, 1, 1))
        shown = bool(h.option("foot", True))                     # without it the downloads are where Playrax has them
        foot = [self.foot()] if shown else [8]
        h.shows_work(shown)
        column(self.top(), (row(8, (frame, 1), 8), 1), *foot, parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.moved(), until=self)
        h.watch(lambda _id: self.redraw(), until=self)
        h.app.notices.changed.connect(self.work.viewport().update)
        self.fill()

    def paintEvent(self, _):                                     # noqa: N802 – Qt
        from PySide6.QtGui import QPainter
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(CHROME))
        p.end()

    @staticmethod
    def frame(p, r) -> None:
        panel(p, r.adjusted(0.5, 0.5, -0.5, -0.5), QColor(BACK), 8, QColor(LINE))

    def moved(self) -> None:
        self.head.setVisible(self.h.looking_at in ("home", "game"))
        self.redraw()

    def redraw(self) -> None:
        for child in self.findChildren(Press):
            child.update()

    # ── along the top ──
    def top(self) -> QWidget:
        h = self.h
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}

        def mark(p, r, b):
            brand(p, QRectF(14, r.center().y() - 15, 30, 30), INK if b.near else "#ececf0")
            sign(p, "chevron_down", QPointF(56, r.center().y() + 1), 13, SOFT, 2.4)
        menu = Press(mark, None, width=72, height=50, tip="Playrax")
        menu.clicked.connect(lambda _=False: h.menu(menu, [
            *(Row(w, run, icon=icon) for n, (icon, w, run) in entries.items() if n in ("add", "console", "logs")),
            Row(tr("library_refresh_button"), h.app.look_again, icon="refresh"), None, Row(tr("gui_settings"), entries["settings"][2], icon="gear"),
            Row(tr("tray_quit"), h.app.request_quit, icon="power")]))

        def arrow(name, run, live):
            return Press(lambda p, r, b: sign(p, name, r.center(), 17, (INK if b.near else "#d4d4da") if live() else "#55555c", 2.2), run, width=34, height=50)

        def place(icon, words, run, on=None):
            def paint(p, r, b):
                box = r.adjusted(2, 9, -2, -9)
                if b.on or b.near:
                    panel(p, box, QColor("#3a3a41" if b.on else "#26262b"), 6)
                ink = INK if b.on or b.near else SOFT
                sign(p, icon, QPointF(box.left() + 20, box.center().y()), 15, ink, 2.0)
                write(p, box.adjusted(36, 0, -6, 0), words, 13.5, ink, bold=500)
            return Press(paint, run, width=round(breadth(words, 13.5, 500)) + 52, height=50, on=on)

        def tool(icon, tip, run, on=None):
            def paint(p, r, b):
                if b.near or b.on:
                    panel(p, QRectF(r.center().x() - 16, r.center().y() - 16, 32, 32), QColor("#3a3a41" if b.on else "#2e2e34"), 6)
                sign(p, icon, r.center(), 17, INK if b.near or b.on else SOFT)
            return Press(paint, run, width=38, height=50, tip=tip, on=on)
        first = row(menu, 4, arrow("chevron_left", self.go_back, lambda: h.looking_at != "home" or self.pages.currentIndex() == 2),
                    arrow("chevron_right", lambda: h.open_game(h.selected()), lambda: h.at_home and h.selected() is not None), 14)
        if "store" in entries:
            first.addWidget(place("bag", tr("gui_store_word"), entries["store"][2], lambda: h.looking_at == "store"))
        first.addWidget(place("logs", tr("gui_library_label"), self.library, lambda: h.looking_at in ("home", "game", "details") and self.pages.currentIndex() != 2))
        for name, icon, words, run in h.extension_entries():
            first.addWidget(place(icon, words, run, (lambda n=name: h.looking_at == n[5:]) if name.startswith("page:") else None))
        first.addStretch(1)
        if "console" in entries:
            first.addWidget(tool("fullscreen", entries["console"][1], entries["console"][2]))
        first.addWidget(tool("gear", tr("gui_settings"), entries["settings"][2], lambda: h.looking_at == "settings"))
        h.dock_notices(first)
        first.addSpacing(14)
        bar = Painted(lambda p, r: p.fillRect(r, QColor(CHROME)), height=50)
        column(first, parent=bar)
        return bar

    def go_back(self) -> None:
        if self.h.at_place:
            self.h.go_back()
        elif self.h.at_home and self.pages.currentIndex() == 2:
            self.show_tab(self.tab)
        else:
            self.library()

    def library(self) -> None:
        self.h.show_home()
        self.show_tab(self.tab)

    # ── over the covers ──
    def header(self) -> QWidget:
        h = self.h
        bar = Painted(lambda *_: None, height=76)

        def tab(key, words):
            def paint(p, r, b):
                write(p, r.adjusted(0, 0, 0, -4), words, 14, INK if b.on or b.near else SOFT, bold=500, align=MIDDLE)
                if b.on:
                    p.fillRect(QRectF(r.left() + 9, r.bottom() - 3, r.width() - 18, 2), QColor(BLUE))
            return Press(paint, lambda: (h.show_home(), self.show_tab(key)), width=round(breadth(words, 14, 500)) + 20, height=38,
                         on=lambda: self.tab == key and self.pages.currentIndex() != 2)
        search = Search(h, f"QLineEdit{{background:#18181c;border:1px solid #38383f;border-radius:17px;color:{INK};padding:0 14px 0 38px;font-size:13.5px;min-height:32px;}}"
                           "QLineEdit:hover{border-color:#5a5a63;}QLineEdit:focus{border-color:#8a8a94;}", icon_at=14, icon_size=14)
        search.setFixedWidth(286)
        search.textEdited.connect(lambda _t: h.at_home or self.library())

        def look_again(p, r, b):
            pill(p, r, b.near)
            sign(p, "refresh", r.center(), 15, INK if b.near else SOFT, 2.0)

        def seen_as(p, r, b):
            pill(p, r, b.near)
            sign(p, "list" if self.listed else "grid", QPointF(21, r.center().y()), 15, INK, 2.0)
            sign(p, "chevron_down", QPointF(r.right() - 17, r.center().y()), 12, SOFT, 2.4)
        view = Press(seen_as, None, width=62, height=34, tip=tr("menu_view"))
        view.clicked.connect(lambda _=False: h.menu(view, [Row(tr("view_grid"), lambda: self.list_view(False), icon="grid", on=not self.listed, many=False),
                                                           Row(tr("view_list"), lambda: self.list_view(True), icon="list", on=self.listed, many=False)]))

        def filters(p, r, b):
            box, many = r.adjusted(0, 4, -4, -4), h.filtering()
            pill(p, box, b.near)
            sign(p, "filter", QPointF(box.left() + 20, box.center().y()), 14, INK, 2.0)
            write(p, box.adjusted(36, 0, -8, 0), tr("gui_filter_sort"), 13.5, "#e4e4e8", bold=500)
            if many:
                dot = QRectF(r.right() - 17, 0, 17, 17)
                panel(p, dot, QColor(BLUE), 8.5)
                write(p, dot, str(many), 11, BACK, bold=700, align=MIDDLE)
        narrow = Press(filters, None, width=round(breadth(tr("gui_filter_sort"), 13.5, 500)) + 58, height=42)
        narrow.clicked.connect(lambda _=False: h.filter_menu(narrow))
        line = row(31, tab("all", tr("gui_games_word")), 8, tab("recent", tr("sort_recent")), 8, tab("favorites", tr("gui_favorites")), 8,
                   tab("collections", tr("gui_collections")), None, search, 12, Press(look_again, h.app.look_again, width=34, height=34, tip=tr("library_refresh_button")), 8, view, 8,
                   narrow, 36)
        column(None, line, None, parent=bar)
        return bar

    def list_view(self, on: bool) -> None:
        """A list with the game beside it, or the wall of covers."""
        self.listed = on
        self.h.open_game(self.h.selected()) if on and self.h.selected() is not None else self.library()

    def show_tab(self, key: str) -> None:
        self.tab = key
        self.pages.setCurrentIndex(1 if key == "collections" else 0)
        self.fill()

    def fill(self, *_args) -> None:
        h, games = self.h, self.h.visible()
        names = bool(h.option("names", False))
        look = Look(width=168, ratio=4 / 3, gap=(12, 14 if names else 12), radius=8, foot=44 if names else 0.0)
        if self.tab == "recent":
            sections = recently(h, games, Look(width=168, ratio=4 / 3, gap=(12, 14), radius=8, foot=44), heading=42)
            self.wall.empty = tr("recent_none")
        elif self.tab == "favorites":
            sections, self.wall.empty = [Section("", [g for g in games if h.is_favorite(g)], look, heading=0)], True
        elif self.tab.startswith("+"):
            sections, self.wall.empty = [Section(self.tab[1:], h.collections().get(self.tab[1:], []), look, heading=46)], True
        else:
            sections, self.wall.empty = shelves(h, games, look, heading=42), True
        self.wall.show_sections(sections)
        self.shelves.viewport().update()
        self.redraw()

    def heading(self, p, r, section, _n, wall) -> None:
        x = 0.0
        if self.tab.startswith("+"):
            back = QRectF(r.left() - 6, r.top() + 4, 26, 26)
            sign(p, "chevron_left", back.center(), 17, INK if wall.over(back) else SOFT, 2.2)
            wall.hot("back", back)
            x = 28.0
        write(p, r.adjusted(x, 0, 0, -8), section.title, 17, INK, bold=700)

    def pressed(self, what: str, game) -> None:
        if what == "back":
            self.show_tab("collections")
        elif what == "play":
            self.h.play(game)
        elif what == "menu":
            self.h.game_menu(game, QCursor.pos())

    def card(self, c) -> None:
        p, box = c.p, c.box
        waiting = c.state in ("install", "missing")
        if waiting and c.near < 1:
            panel(p, box, QColor(16, 16, 20, round(120 * (1 - c.near))), 8)
        if c.foot.height():
            write(p, QRectF(c.foot.left(), c.foot.top() + 5, c.foot.width(), 18), c.game.name, 13, INK, bold=600)
            write(p, QRectF(c.foot.left(), c.foot.top() + 22, c.foot.width(), 16), f"{last_played(self.h, c.game)}  ·  {played(c.game)}", 11.5, SOFT)
        if c.state == "stop" and c.near <= 0:
            panel(p, QRectF(box.right() - 24, box.top() + 10, 14, 14), QColor("#3ecf6b"), 7, QColor(0, 0, 0, 120), 2)
        if c.near <= 0:
            return
        p.setOpacity(c.near)
        g = QLinearGradient(box.topLeft(), box.bottomLeft())
        g.setColorAt(0.45, QColor(0, 0, 0, 0))
        g.setColorAt(1.0, QColor(0, 0, 0, 215))
        panel(p, box, g, 8)
        panel(p, box.adjusted(1, 1, -1, -1), QColor(0, 0, 0, 0), 7, QColor(255, 255, 255, 210), 2)
        go = QRectF(box.left() + 10, box.bottom() - 42, box.width() - 58, 32)
        panel(p, go, QColor("#6fd2ff" if c.over(go) else BLUE), 7)
        icon = {"stop": "stop", "install": "download", "progress": "download", "update": "refresh", "ext_update": "refresh"}.get(c.state, "play")
        words = self.h.action_text(c.game)
        x = go.center().x() - (breadth(words, 13, 600) + 20) / 2
        sign(p, icon, QPointF(max(go.left() + 14, x + 6), go.center().y()), 13, BACK, 2.6)
        write(p, QRectF(max(go.left() + 26, x + 20), go.top(), go.right() - max(go.left() + 26, x + 20) - 4, go.height()), words, 13, BACK, bold=600)
        c.hot("play", go)
        dots = QRectF(box.right() - 42, box.bottom() - 42, 32, 32)
        panel(p, dots, QColor("#5a5a62" if c.over(dots) else "#3a3a41"), 7)
        sign(p, "more", dots.center(), 16, INK, 2.4)
        c.hot("menu", dots)
        p.setOpacity(1)

    # ── the collections, as cards with what is in them ──
    def collections_page(self, c) -> float:
        h, p = self.h, c.p
        names = h.app.library.collections()
        inside = h.collections()
        count = max(1, int((c.w - 80 + 14) // (360 + 14)))
        wide = (c.w - 80 - 14 * (count - 1)) / count
        new = QRectF(40, 10, wide, 212)
        panel(p, new, QColor("#141418" if c.over(new) else BACK), 12)
        from PySide6.QtGui import QPen
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#6a6a73" if c.over(new) else "#3d3d44"), 1.2, Qt.PenStyle.DashLine))
        p.drawRoundedRect(new, 12, 12)
        panel(p, QRectF(new.center().x() - 20, new.center().y() - 34, 40, 40), QColor("#36363c"), 20)
        sign(p, "plus", QPointF(new.center().x(), new.center().y() - 14), 15, INK, 2.4)
        write(p, QRectF(new.left(), new.center().y() + 18, new.width(), 24), tr("menu_new_collection"), 14, INK, bold=600, align=MIDDLE)
        c.hot(new, lambda: h.open("new_collection"))
        for i, name in enumerate(names, 1):
            box = QRectF(40 + (i % count) * (wide + 14), 10 + (i // count) * 226, wide, 212)
            panel(p, box.adjusted(0.5, 0.5, -0.5, -0.5), QColor("#1f1f24" if c.over(box) else RAISED), 12, QColor(LINE))
            write(p, QRectF(box.left() + 20, box.top() + 18, box.width() - 70, 24), name, 14.5, INK, bold=600)
            some = inside.get(name, [])
            write(p, QRectF(box.left() + 20, box.top() + 42, box.width() - 40, 20), tr("count_items", count=len(names[name])), 12.5, SOFT)
            each = (box.width() - 40 - 18) / 4
            for k, game in enumerate(some[:4]):
                c.picture(QRectF(box.left() + 20 + k * (each + 6), box.top() + 74, each, 118), "cover", radius=5, up=0.5, game=game)
            c.hot(box, lambda name=name: self.show_shelf(name))
        return 10 + (len(names) // count + 1) * 226 + 20

    def show_shelf(self, name: str) -> None:
        self.tab = "+" + name
        self.pages.setCurrentIndex(0)
        self.fill()

    # ── along the foot ──
    def foot(self) -> QWidget:
        h = self.h

        def last(p, r, b):
            ink = INK if b.near else SOFT
            sign(p, "clock", QPointF(20, r.center().y()), 15, ink, 1.9)
            x = 36 + write(p, r.adjusted(36, 0, 0, 0), tr("sort_recent"), 13, ink, bold=500)
            sign(p, "chevron_down", QPointF(x + 14, r.center().y()), 12, ink, 2.2)
        recent = Press(last, None, width=210, height=42)

        def open_recent():
            games = sorted((g for g in h.games() if h.last_played(g)), key=h.last_played, reverse=True)[:8]
            h.menu(recent, [Row(g.name, lambda g=g: h.open_game(g), note=last_played(h, g)) for g in games] or [Row(tr("recent_none"), heading=True)], width=320)
        recent.clicked.connect(lambda _=False: open_recent())

        def work(p, r, b):
            busy = h.app.notices.work()
            ink = INK if b.near or self.pages.currentIndex() == 2 and h.at_home else SOFT
            if not busy:
                words = tr("gui_downloads_word")
                x = r.center().x() - breadth(words, 13, 500) / 2
                sign(p, "download", QPointF(x - 14, r.center().y()), 15, ink, 2.0)
                write(p, QRectF(x, 0, 200, r.height()), words, 13, ink, bold=500)
                return
            one, box = busy[0], QRectF(r.center().x() - 210, 0, 420, r.height())
            write(p, box.adjusted(0, 0, 0, -8), tr("work_paused") if one.paused else self.name_of(one), 13, INK, bold=500)
            write(p, box.adjusted(0, 0, 0, -8), "  ·  ".join(filter(None, (one.pace, f"{one.percent}%" if one.total > 0 else ""))), 12.5, SOFT, align=RIGHT)
            bar = QRectF(box.left(), r.bottom() - 10, box.width(), 3)
            panel(p, bar, QColor("#3a3a41"), 1.5)
            panel(p, QRectF(bar.left(), bar.top(), bar.width() * max(0.02, one.fraction), 3), QColor("#ff8a5c"), 1.5)
        middle = Press(work, self.show_work, height=42)
        h.app.notices.changed.connect(middle.update)
        bar = Painted(lambda p, r: p.fillRect(r, QColor(CHROME)), height=42)
        row(8, recent, (middle, 1), Painted(lambda *_: None, width=210), 8, parent=bar)
        return bar

    def name_of(self, state) -> str:
        game = self.h.app.library.get(state.key)
        return game.name if game is not None else state.title

    def show_work(self) -> None:
        self.h.show_home()
        self.pages.setCurrentIndex(2)
        self.redraw()

    def downloads_page(self, c) -> float:
        """What is running, with a pause, a stop and how far along it is."""
        h, p, jobs = self.h, c.p, self.h.app.jobs
        left, wide = 40.0, min(c.w - 80, 1180)
        write(p, QRectF(left, 6, wide, 40), tr("gui_downloads_word"), 24, INK, bold=700)
        y, busy = 62.0, h.app.notices.work()
        for state in busy:
            game = h.app.library.get(state.key)
            box = QRectF(left, y, wide, 112)
            panel(p, box, QColor(RAISED), 10)
            x = box.left() + 20
            if game is not None:
                c.picture(QRectF(x, box.top() + 18, 57, 76), "cover", radius=5, up=0.5, game=game)
                x += 77
            write(p, QRectF(x, box.top() + 18, wide - 330, 24), self.name_of(state), 16, INK, bold=700)
            bar = QRectF(x, box.top() + 52, box.right() - 130 - x, 6)
            panel(p, bar, QColor("#3a3a41"), 3)
            g = QLinearGradient(bar.topLeft(), bar.topRight())
            g.setColorAt(0, QColor("#ffb084"))
            g.setColorAt(1, QColor("#f0594a"))
            panel(p, QRectF(bar.left(), bar.top(), bar.width() * max(0.01, state.fraction), 6), g, 3)
            write(p, QRectF(x, box.top() + 68, bar.width(), 22), (tr("work_paused") if state.paused else state.line) + (f"   {state.percent}%" if state.total > 0 else ""), 13, SOFT)
            for k, (icon, run, tip) in enumerate((("play" if state.paused else "pause", lambda s=state: (jobs.resume if s.paused else jobs.pause)(s.key), tr("work_go_on") if state.paused else tr("work_pause")),
                                                  ("close", lambda s=state: jobs.cancel(s.key), tr("notices_stop")))):
                b = QRectF(box.right() - 104 + k * 44, box.top() + 36, 36, 36)
                panel(p, b, QColor(HOVER if c.over(b) else "#2a2a30"), 7)
                sign(p, icon, b.center(), 15, INK, 2.4)
                c.hot(b, run, tip)
            y += 124
        if not busy:
            write(p, QRectF(left, y, wide, 26), tr("notices_none_running"), 14, SOFT)
            y += 50
        waiting = [g for g in h.games() if h.action_for(g)[0] in ("update", "ext_update")]
        if waiting:
            write(p, QRectF(left, y + 8, wide, 30), tr("gui_updates_word"), 17, INK, bold=700)
            y += 50
        for game in waiting:
            box = QRectF(left, y, wide, 64)
            p.fillRect(QRectF(left, box.bottom(), wide, 1), QColor(LINE))
            c.picture(QRectF(left, y + 8, 36, 48), "cover", radius=4, up=0.5, game=game)
            write(p, QRectF(left + 54, y, wide - 250, 64), game.name, 14.5, INK, bold=600)
            words = h.action_text(game)
            b = QRectF(box.right() - breadth(words, 13, 600) - 44, y + 15, breadth(words, 13, 600) + 44, 34)
            panel(p, b, QColor("#6fd2ff" if c.over(b) else BLUE), 7)
            sign(p, "refresh", QPointF(b.left() + 17, b.center().y()), 13, BACK, 2.4)
            write(p, b.adjusted(30, 0, 0, 0), words, 13, BACK, bold=600)
            c.hot(b, lambda g=game: h.play(g))
            y += 65
        return y + 30


class GamePage(QWidget):
    """The list down the left, and beside it the game: its picture, the row with Play in it, and two cards."""

    def __init__(self, h):
        super().__init__()
        self.h, self.sizes = h, {}
        self.page = Canvas(h, self.paint, back=lambda p, r: p.fillRect(r, QColor(BACK)))
        view = h.library_view
        view.setFixedWidth(312)
        row(28, view, (self.page, 1), parent=self)
        view.show()

    def show_game(self, game) -> None:
        self.page.show_game(game)
        if game is not None and game.id not in self.sizes:
            self.sizes[game.id] = ""
            size_on_disk(self.h, game, lambda words, i=game.id: (self.sizes.__setitem__(i, words), self.page.viewport().update()), until=self)

    def paint(self, c) -> float:
        h, p, game = self.h, c.p, c.game
        if game is None:
            return 0
        left, wide = 18.0, c.w - 58
        hero = QRectF(left, 8, wide, min(wide * 0.52, max(300.0, c.h * 0.62)))
        panel(p, hero, QColor(RAISED), 14)
        if not c.picture(hero, "hero", radius=14):
            c.picture(hero, "cover", radius=14, up=0.2)
        if c.has_picture("logo"):
            g = QLinearGradient(hero.topLeft(), hero.topRight())
            g.setColorAt(0, QColor(0, 0, 0, 130))
            g.setColorAt(0.6, QColor(0, 0, 0, 0))
            panel(p, hero, g, 14)
            c.picture(QRectF(hero.left() + wide * 0.06, hero.center().y() - hero.height() * 0.2, wide * 0.34, hero.height() * 0.4), "logo", whole=True)
        else:
            g = QLinearGradient(hero.topLeft(), hero.bottomLeft())
            g.setColorAt(0.5, QColor(0, 0, 0, 0))
            g.setColorAt(1, QColor(0, 0, 0, 190))
            panel(p, hero, g, 14)
            write(p, QRectF(hero.left() + 28, hero.bottom() - 70, wide - 56, 48), game.name, 34, INK, bold=800)
        panel(p, hero.adjusted(0.5, 0.5, -0.5, -0.5), QColor(0, 0, 0, 0), 14, QColor(255, 255, 255, 34))
        # The row under it.
        y = hero.bottom() + 22
        go = QRectF(left, y, 236, 46)
        plain = c.mode in ("stop", "stopping", "busy")
        panel(p, go, QColor("#4a4a52" if plain and c.over(go) else "#36363c" if plain else "#6fd2ff" if c.over(go) else BLUE), 9)
        if 0 <= c.share:
            p.save()
            panel(p, go, QColor("#1d4a60"), 9)
            p.setClipRect(QRectF(go.left(), go.top(), go.width() * c.share, go.height()))
            panel(p, go, QColor(BLUE), 9)
            p.restore()
        ink = INK if plain or 0 <= c.share < 0.5 else BACK
        x = go.center().x() - (breadth(c.words, 14, 700) + 24) / 2
        sign(p, {"stop": "stop", "install": "download", "progress": "download", "update": "refresh", "ext_update": "refresh"}.get(c.mode, "play"), QPointF(x + 7, go.center().y()), 15, ink, 2.8)
        write(p, QRectF(x + 24, go.top(), go.right() - x - 28, go.height()), c.words, 14, ink, bold=700)
        c.hot(go, c.play, h.status_text(game))
        x, loved = go.right() + 8, h.is_favorite(game)
        for icon, run, tip in (("star_filled" if loved else "star", lambda: (h.favorite(game), self.page.viewport().update()), tr("menu_unfavorite" if loved else "menu_favorite")),
                               ("sliders", lambda: h.open("properties", game), tr("gui_properties")), ("image", lambda: h.open("artwork", game), tr("gui_edit_artwork")),
                               ("more", lambda: h.game_menu(game, QCursor.pos(), include_play=False), tr("gui_more_word"))):
            b = QRectF(x, y, 46, 46)
            panel(p, b, QColor("#4a4a52" if c.over(b) else "#36363c"), 9)
            sign(p, icon, b.center(), 17, BLUE if icon == "star_filled" else INK, 2.0)
            c.hot(b, run, tip)
            x += 54
        saved = save_state(h, game)                      # the year is among the details under it as well
        facts = [(tr("gui_size_on_disk"), self.sizes.get(game.id) or "–"), (tr("gui_last_played"), last_played(h, game)),
                 (tr("save_caption"), saved[0]) if saved is not None else (tr("gui_released"), release_year(game) or "–")]
        room = (left + wide - x - 20) / 3
        if room > 96:
            each = min(174.0, room)
            for k, (title, value) in enumerate(facts):
                at = left + wide - each * (3 - k)
                if k:
                    p.fillRect(QRectF(at, y + 2, 1, 42), QColor("#45454c"))
                write(p, QRectF(at + 26, y, each - 30, 20), title, 12.5, SOFT)
                write(p, QRectF(at + 26, y + 22, each - 30, 24), value, 15.5, INK, bold=700)
        # Two cards.
        y += 84
        two = c.w > 820
        half = (wide - 26) / 2 if two else wide
        write(p, QRectF(left, y, half, 26), tr("gui_activity_word"), 17, INK, bold=700)
        card = QRectF(left, y + 38, half, 152)
        panel(p, card, QColor(RAISED), 12)
        for k, (icon, title, value) in enumerate((("gamepad", tr("gui_playtime"), played(game)), ("clock", tr("gui_last_played"), last_played(h, game)))):
            at = card.top() + k * 76
            panel(p, QRectF(card.left() + 20, at + 15, 46, 46), QColor("#2a2a30"), 23)
            sign(p, icon, QPointF(card.left() + 43, at + 38), 19, INK)
            write(p, QRectF(card.left() + 82, at + 16, half - 100, 22), title, 14, INK, bold=700)
            write(p, QRectF(card.left() + 82, at + 38, half - 100, 20), value, 12.5, SOFT)
            if not k:
                p.fillRect(QRectF(card.left() + 20, at + 76, half - 40, 1), QColor(LINE))
        foot = card.bottom() + 28
        about = description(game)
        if about:
            write(p, QRectF(left, foot, half, 26), tr("gui_about_this_game"), 17, INK, bold=700)
            foot += 38 + c.prose(QRectF(left, foot + 38, half, 0), 14, "#c9c9cf", link=BLUE, heading=INK) + 24
        x, top = (left + half + 26, y) if two else (left, foot)
        write(p, QRectF(x, top, half, 26), tr("gui_details_word"), 17, INK, bold=700)
        known = details(game)
        rows = [(tr("gui_platform_label"), "Windows" if game.platform == "windows" else "Linux"), (tr("gui_library_label"), "Steam" if game.is_steam else "Playrax"),
                *((tr(k), ", ".join(known.get(n, []))) for n, k in (("developers", "gui_developer"), ("publishers", "gui_publisher"), ("genres", "gui_genres"),
                                                                   ("game_modes", "gui_game_modes"), ("player_perspectives", "gui_perspectives"), ("themes", "gui_themes"))), (tr("gui_released"), release_year(game))]
        rows = [(a, b) for a, b in rows if b]
        card = QRectF(x, top + 38, half, len(rows) * 37 + 16)
        panel(p, card, QColor(RAISED), 12)
        for k, (title, value) in enumerate(rows):
            at = QRectF(card.left() + 20, card.top() + 8 + k * 37, half - 40, 37)
            write(p, at, title, 13, SOFT)
            write(p, at.adjusted(126, 0, 0, 0), value, 13, INK)
            if k:
                p.fillRect(QRectF(at.left(), at.top(), at.width(), 1), QColor(LINE))
        below = card.bottom() + 20
        for name in ("", *h.tabs()):                 # Playrax's own page, and what extensions have about this game
            words = name or tr("gui_all_details")
            b = QRectF(x, below, breadth(words, 13, 500) + 32, 34)
            pill(p, b, c.over(b))
            write(p, b, words, 13, INK, bold=500, align=MIDDLE)
            c.hot(b, lambda name=name: h.show_details(name))
            x += b.width() + 8
        return max(foot, below + 34) + 30
