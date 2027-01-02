"""Lutris' window: one bar along the top, the places games come from down the side, covers with their names, and the chosen game along the foot."""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QScrollArea, QWidget

from playrax.api.layout import (MIDDLE, Covers, Go, Look, MenuLook, Painted, Press, Row, Search, breadth, column, host, last_played, panel, played, recently,
                                row, save_state, shelves, sign, swap, tr, write)

BACK, BAR, SIDE, LINE, HOVER = "#242424", "#303030", "#2a2a2a", "#1b1b1b", "#3c3c3c"
INK, SOFT, AMBER = "#ffffff", "#c0bfbc", "#ff9d2e"
MENU = MenuLook(back="#383838", line="#4c4c4c", ink="#ffffff", soft="#b0b0b0", hover="#4a4a4a", accent=AMBER, on_accent="#242424", radius=12, round_rows=7, tick="box")


def build(window, parent):
    return Otter(host(window), parent)


class Otter(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h, self.place_, self.wide = h, "games", h.remembered("size", 168)
        h.menu_look = MENU
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(20, 14, 20, 16), back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.wall.opened.connect(self.choose)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(lambda game, pos: (self.choose(game), h.game_menu(game, pos)))
        home = Painted(lambda p, r: p.fillRect(r, QColor(BACK)))
        column((self.wall, 1), parent=home)
        h.set_home(home)
        self.foot = Foot(self)
        self.shelves = list(h.app.library.collections())
        self.left = self.side()
        self.line = row((self.left, 0), (column((h.page_area, 1), self.foot), 1))
        column(self.top(), (self.line, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        h.on("game_selected", lambda game: self.foot.show_game(game), until=self)
        self.fill()
        self.foot.show_game(h.selected())

    def redraw(self) -> None:
        self.foot.setVisible(not self.h.at_place and bool(self.h.option("foot", True)))                # it is about the chosen game, which is not to be seen there
        for child in self.findChildren(Press):
            child.update()

    def choose(self, game) -> None:
        """One click chooses a game, and the foot of the window is about it. Its page is a button there."""
        self.wall.choose(game.id)
        self.h.select(game)
        self.foot.show_game(game)

    # ── the bar ──
    def top(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: (p.fillRect(r, QColor(BAR)), p.fillRect(QRectF(0, r.bottom() - 1, r.width(), 1), QColor(LINE))), height=48)

        def tool(icon, tip, run, wide=34, on=None):
            def paint(p, r, b):
                if b.near or b.on:
                    panel(p, r, QColor("#525252" if b.on else "#474747"), 6)
                sign(p, icon, r.center(), 17, INK, 2.0)
            button = Press(paint, None, width=wide, height=34, tip=tip, on=on)
            button.clicked.connect(lambda _=False: run(button))
            return button
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        search = Search(h, f"QLineEdit{{background:{HOVER};border:1px solid {HOVER};border-radius:6px;color:{INK};padding:0 10px 0 34px;font-size:14px;min-height:30px;}}"
                           f"QLineEdit:focus{{border-color:{AMBER};}}", icon_at=11)
        search.setMaximumWidth(560)
        search.textEdited.connect(lambda _t: h.show_home())

        def more(button):
            h.menu(button, [*(entries[n][1:] for n in ("console", "logs") if n in entries), None, Row(tr("sort_title"), heading=True), *h.order_rows(), None,
                            entries["settings"][1:]])
        left = [tool(entries["add"][0], entries["add"][1], lambda _b: entries["add"][2]())] if "add" in entries else []
        if "store" in entries:
            left.append(tool("bag", entries["store"][1], lambda _b: entries["store"][2](), on=lambda: h.looking_at == "store"))
        line = row(10, *left, None, (search, 6), None, tool("grid", tr("gui_size_word"), self.sizes),
                   tool("filter", tr("gui_filter_panel_title"), lambda b: h.filter_menu(b)), tool("gear", tr("gui_settings"), lambda _b: entries["settings"][2](), on=lambda: h.looking_at == "settings"),
                   tool("more", tr("gui_more_word"), more), 4)
        h.dock_notices(line)
        line.addSpacing(10)
        column(7, line, 7, parent=bar)
        return bar

    SIZES = ((112, "gui_size_small"), (140, "gui_size_medium"), (168, "gui_size_large"), (232, "gui_size_huge"))

    def sizes(self, button) -> None:
        self.h.menu(button, [Row(tr(words), lambda w=w: self.resize_covers(w), on=lambda w=w: self.wide == w, keep=True, many=False) for w, words in self.SIZES])

    def resize_covers(self, wide: int) -> None:
        self.wide = wide
        self.h.remember("size", wide)
        self.fill()

    # ── down the side ──
    def side(self) -> QWidget:
        h = self.h
        inner = Painted(lambda p, r: p.fillRect(r, QColor(SIDE)))

        def caption(words):
            def paint(p, r):
                write(p, QRectF(14, 8, r.width() - 20, 22), words, 14, SOFT)
                p.fillRect(QRectF(14, r.bottom() - 4, r.width() - 26, 1), QColor("#454545"))
            return Painted(paint, height=40)

        def place(icon, words, run, on=None):
            def paint(p, r, b):
                box = r.adjusted(6, 1, -8, -1)
                if b.on or b.near:
                    panel(p, box, QColor(HOVER if b.on else "#333333"), 5)
                sign(p, icon, QPointF(26, r.center().y()), 16, INK, 1.9)
                write(p, r.adjusted(44, 0, -14, 0), words, 14, INK, bold=500 if b.on else False)
            return Press(paint, run, height=31, on=on)
        go = lambda key: (lambda: self.show_place(key), lambda: self.place_ == key and h.looking_at in ("home", "game"))      # noqa: E731
        self.sources = h.sources()
        parts = [caption(tr("gui_library_label")), place("gamepad", tr("gui_games_word"), *go("games")), place("clock", tr("gui_recent_games"), *go("recent")),
                 place("star", tr("gui_favorites"), *go("favorites")), place("warning", tr("gui_missing_word"), *go("missing")),
                 caption(tr("store_sources")), *(place(icon, words, *go("from:" + key)) for key, words, icon in self.sources)]
        if self.shelves:
            parts += [caption(tr("gui_collections")), *(place("folder", name, *go("+" + name)) for name in self.shelves)]
        others = h.extension_entries()
        if others:
            parts += [caption(tr("settings_extensions")), *(place(icon, words, run) for _name, icon, words, run in others)]
        parts += [caption(tr("settings_proton")), place("wine", tr("gui_manage_word"), lambda: h.open("settings", "runners"))]
        column(6, *parts, None, parent=inner)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(214)
        scroll.setWidget(inner)
        scroll.setStyleSheet(f"QScrollArea{{border:none;border-right:1px solid {LINE};background:{SIDE};}}")
        return scroll

    def show_place(self, key: str) -> None:
        self.place_ = key
        self.h.show_home()
        self.fill()

    def fill(self, *_args) -> None:
        h, games, names = self.h, self.h.visible(), list(self.h.app.library.collections())
        if names != self.shelves or h.sources() != self.sources:     # one more, one less, or another name for it
            self.shelves = names
            self.left = swap(self.line, self.left, self.side())
            if self.place_[:1] == "+" and self.place_[1:] not in names or self.place_.startswith("from:") and self.place_[5:] not in [s[0] for s in self.sources]:
                self.place_ = "games"
        key = self.place_
        names = bool(h.option("names", True))
        look = Look(width=self.wide, ratio=4 / 3, gap=(18, 10 if names else 18), radius=6, foot=46 if names else 0, fill=False)
        self.wall.empty = tr("recent_none") if key == "recent" else True
        if key == "recent":                              # by when, and wide: not the same page in another order
            self.wall.show_sections(recently(h, games, Look(width=self.wide * 1.9, ratio=0.47, gap=(18, 10), radius=6, foot=50, fill=False), heading=44))
            self.redraw()
            return
        if key == "favorites":
            games = [g for g in games if h.is_favorite(g)]
        elif key == "missing":
            games = [g for g in games if self.wall.standing(g) == "missing"]
        elif key.startswith("from:"):
            games = [g for g in games if h.source(g) == key[5:]]
        elif key.startswith("+"):
            games = h.collections().get(key[1:], [])
        self.wall.show_sections(shelves(h, games, look, heading=44))
        self.redraw()

    @staticmethod
    def heading(p, r, section, _n, _wall) -> None:
        write(p, r.adjusted(0, 0, 0, -6), section.title, 16, INK, bold=700)

    def card(self, c) -> None:
        p, box, foot = c.p, c.box, c.foot
        if c.chosen or c.near:
            line = QColor(AMBER) if c.chosen else QColor(255, 255, 255, round(110 * c.near))
            panel(p, box.adjusted(-2, -2, 2, 2), QColor(0, 0, 0, 0), 8, line, 2.5 if c.chosen else 1.5)
        badge = QRectF(box.right() - 23, box.bottom() - 23, 20, 20)
        panel(p, badge, QColor(20, 20, 20, 190), 4)
        sign(p, "grid" if c.game.platform == "windows" else "terminal", badge.center(), 13, INK, 2.0)
        if c.state == "stop":
            panel(p, QRectF(box.left() + 6, box.top() + 6, 12, 12), QColor("#57e389"), 6, QColor(0, 0, 0, 120))
        if box.width() > box.height():
            write(p, QRectF(foot.left(), foot.top() + 5, foot.width(), 18), c.game.name, 13, INK, bold=600, align=MIDDLE)
            write(p, QRectF(foot.left(), foot.top() + 22, foot.width(), 18), f"{last_played(self.h, c.game)}  ·  {played(c.game)}", 12, SOFT, align=MIDDLE)
            return
        if not foot.height():
            return
        # Two lines, in the middle, as many as the name needs.
        words, lines, line = c.game.name.split(), [], ""
        for word in words:
            if line and breadth(f"{line} {word}", 13) > foot.width() - 4:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        lines = [*lines, line]
        if len(lines) > 2:
            lines = [lines[0], " ".join(lines[1:])]
        for i, one in enumerate(lines):
            write(p, QRectF(foot.left(), foot.top() + 5 + i * 17, foot.width(), 18), one, 13, INK, align=MIDDLE)


class Foot(Painted):
    """What is chosen, the button to play it, and three facts."""

    def __init__(self, window):
        super().__init__(self.paint_it, height=92)
        h = self.h = window.h
        self.game = None
        self.go = Go(h, self.paint_go, width=128, height=34)

        def square(icon, tip, run):
            def paint(p, r, b):
                panel(p, r, QColor("#4d4d4d" if b.near else "#3f3f3f"), 6)
                sign(p, icon, r.center(), 16, INK, 2.0)
            button = Press(paint, None, width=36, height=34, tip=tip)
            button.clicked.connect(lambda _=False: self.game is not None and run(button))
            return button
        column(44, row(16, self.go, 6, square("chevron_up", tr("gui_more_word"), lambda b: h.game_menu(self.game, b.mapToGlobal(b.rect().bottomLeft()), include_play=False)), 6,
                       square("sliders", tr("gui_properties"), lambda _b: h.open("properties", self.game)), 6,
                       square("info", tr("gui_details_word"), lambda _b: h.show_home() if not h.at_home else h.open_game(self.game)), None), None, parent=self)
        h.watch(lambda _id: self.update(), until=self)

    def show_game(self, game) -> None:
        self.game = game
        self.setVisible(game is not None and bool(self.h.option("foot", True)))
        if game is not None:
            self.go.show_game(game)
        self.update()

    def paint_it(self, p, r) -> None:
        p.fillRect(r, QColor(BAR))
        p.fillRect(QRectF(0, 0, r.width(), 1), QColor(LINE))
        if self.game is None:
            return
        write(p, QRectF(16, 10, r.width() - 32, 28), self.game.name, 18, INK, bold=700)
        x, saved = 300.0, save_state(self.h, self.game)
        for title, value in ((tr("save_caption") + ":", saved[0]) if saved is not None else ("", ""), (tr("gui_platform_label") + ":", "Windows" if self.game.platform == "windows" else "Linux"),
                             (tr("gui_last_played") + ":", last_played(self.h, self.game)), (tr("gui_playtime") + ":", played(self.game))):
            if not value:
                continue
            write(p, QRectF(x, 43, 170, 18), title, 13, SOFT)
            write(p, QRectF(x, 61, 170, 20), value, 14, INK, bold=700)
            x += max(130.0, breadth(value, 14, 700) + 34)

    def paint_go(self, p, r, b) -> None:
        fill = "#c01c28" if b.mode == "stop" else "#4d4d4d" if b.near else "#3f3f3f"
        panel(p, r, QColor(fill), 6)
        if 0 <= b.share < 1:
            panel(p, QRectF(0, 0, r.width() * b.share, r.height()), QColor(AMBER), 6)
        write(p, r, b.words, 14, INK, bold=700, align=MIDDLE)
