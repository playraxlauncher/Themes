"""Heroic's window: places down the side, categories and filters over the covers, letters to jump by, and two panels for a game."""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QCursor, QLinearGradient
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (MIDDLE, RIGHT, Canvas, Covers, Look, MenuLook, Painted, Press, Row, Search, Section, across, brand, breadth, column,
                                description, details, host, last_played, mark, panel, played, recently, release_year, row, save_state, shelves, sign, size_on_disk,
                                tr, write)

BACK, SIDE, FIELD, DIM = "#070a0b", "#161c1e", "#272f31", "#51595a"
INK, PALE, SOFT, CYAN, GREEN, LILAC = "#caf3fd", "#d1e4e9", "#a8aeaf", "#1de8f5", "#0ce396", "#bfb3ff"
MENU = MenuLook(back=SIDE, line="#3a4547", ink="#a5edfd", soft=SOFT, hover=FIELD, accent=CYAN, on_accent=BACK, radius=4, round_rows=3, row=32, size=14, tick="box")
LETTERS = [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "#"]


def build(window, parent):
    return Valhalla(host(window), parent)


class Valhalla(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h, self.loved, self.letter, self.list_ = h, False, "", False
        h.menu_look = MENU
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(16, 8, 16, 24), back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        home = Painted(lambda p, r: p.fillRect(r, QColor(BACK)))
        column(self.header(), (self.wall, 1), parent=home)
        h.set_home(home)
        h.set_game_page(GamePage(h))
        row((self.side(), 0), (h.page_area, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        h.app.notices.changed.connect(self.redraw_)
        self.fill()

    def redraw(self) -> None:
        for child in self.findChildren(Press):
            child.update()

    def redraw_(self, *_args) -> None:
        self.redraw()

    # ── down the side ──
    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: p.fillRect(r, QColor(SIDE)), width=240)

        def place(icon, words, run, on=None, note=lambda: ""):
            def paint(p, r, b):
                if b.on:
                    p.fillRect(r, QColor(BACK))
                ink = "#a5edfd" if b.on or b.near else PALE
                sign(p, icon, QPointF(28, r.center().y()), 18, ink, 2.1)
                write(p, r.adjusted(50, 0, -50, 0), words, 15.5, ink)
                if note():
                    write(p, r.adjusted(0, 0, -16, 0), note(), 13, CYAN, bold=600, align=RIGHT)
            return Press(paint, run, height=35, on=on)

        def line():
            return Painted(lambda p, r: p.fillRect(QRectF(8, r.center().y(), r.width() - 16, 1), QColor(FIELD)), height=10)

        def busy():
            work = h.app.notices.work()
            return f"{work[0].percent}%" if work and work[0].total > 0 else "…" if work else ""
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        have = lambda name: [place(*entries[name], lambda: h.looking_at == name)] if name in entries else []            # noqa: E731
        downloads = place("disk", tr("gui_downloads_word"), None, note=busy)
        downloads.clicked.connect(lambda _=False: h.app.window.notices.toggle())
        from playrax import __version__

        def foot(p, r):
            write(p, QRectF(13, 0, 200, r.height()), "Playrax", 12.5, SOFT)
            write(p, QRectF(13 + breadth("Playrax", 12.5) + 6, 0, 120, r.height()), __version__, 12.5, PALE, bold=600)
        column(Painted(lambda p, r: brand(p, QRectF(r.center().x() - 23, 18, 46, 46), CYAN), height=76),
               place("gamepad", tr("gui_library_label"), self.library, lambda: h.looking_at in ("home", "game", "details")), *have("store"),
               *(place(icon, words, run, (lambda n=name: h.looking_at == n[5:]) if name.startswith("page:") else None) for name, icon, words, run in h.extension_entries()),
               line(), place("sliders", tr("gui_settings"), entries["settings"][2], lambda: h.looking_at == "settings"), *have("console"), downloads,
               place("wine", tr("settings_proton"), lambda: h.open("settings", "runners")), line(), *have("logs"),
               place("power", tr("tray_quit"), h.app.request_quit), None, Painted(foot, height=22), 14, parent=box)
        return box

    def library(self) -> None:
        self.h.show_home()

    # ── over the covers ──
    def header(self) -> QWidget:
        h = self.h
        search = Search(h, f"QLineEdit{{background:{SIDE};border:1px solid {SIDE};border-radius:16px;color:#a5edfd;padding:0 16px 0 54px;font-size:15.5px;min-height:42px;}}"
                           f"QLineEdit:focus{{border-color:{CYAN};}}", icon_at=20, icon_size=18)
        search.setMaximumWidth(700)

        def split(words, opened):
            def paint(p, r, b):
                panel(p, r, QColor("#323c3f" if b.near else FIELD), 4)
                write(p, r.adjusted(0, 0, -40, 0), words, 15.5, "#a5edfd", align=MIDDLE)
                p.fillRect(QRectF(r.right() - 41, 7, 1, r.height() - 14), QColor(DIM))
                sign(p, "chevron_down", QPointF(r.right() - 20, r.center().y()), 14, "#a5edfd", 2.6)
            button = Press(paint, None, width=round(breadth(words, 15.5)) + 82, height=40)
            button.clicked.connect(lambda _=False: opened(button))
            return button

        def shelves(button):
            rows = next((rows for title, rows in h.filters() if title == tr("gui_collections")), [])
            h.menu(button, [*(rows or [Row(tr("collections_empty"), heading=True)]), None, Row(tr("menu_new_collection"), lambda: h.open("new_collection"), icon="plus")], width=230)

        def title(p, r):
            words = tr("gui_all_games")
            x = write(p, r, words, 19, INK, bold=500) + 13
            count = str(len(h.visible()))
            chip = QRectF(x, r.center().y() - 17, breadth(count, 15.5) + 16, 34)
            panel(p, chip, QColor(FIELD), 4)
            write(p, chip, count, 15.5, INK, align=MIDDLE)
        self.title = Painted(title, height=40)
        self.title.setFixedWidth(round(breadth(tr("gui_all_games"), 19, 500)) + 66)
        entries = {name: (words, run) for name, _icon, words, run in h.entries()}

        def add(p, r, b):
            panel(p, r, across(r, "#8bffff" if b.near else "#86b6ff", "#18dfec"), r.height() / 2)
            write(p, r, entries["add"][0].upper(), 14, BACK, bold=500, align=MIDDLE)

        def tool(icon, tip, run, on=lambda: False):
            def paint(p, r, b):
                sign(p, icon, r.center(), 19, CYAN if on() else "#a5edfd" if b.near else SOFT, 2.1)
            button = Press(paint, None, width=50, height=36, tip=tip)
            button.clicked.connect(lambda _=False: run(button))
            return button
        first = row(16, (search, 1), None, split(tr("gui_collections"), shelves), 16, split(tr("gui_filter_word"), lambda b: h.filter_menu(b, sort=False)), 16)
        second = row(16, self.title, 14)
        if "add" in entries:
            second.addWidget(Press(add, entries["add"][1], width=round(breadth(entries["add"][0].upper(), 14, 500)) + 34, height=35))
        second.addStretch(1)
        for one in (tool("sort", tr("sort_title"), lambda b: h.menu(b, h.order_rows())), tool("star", tr("gui_favorites"), lambda _b: self.love(), lambda: self.loved),
                    tool("filter", tr("gui_reset_filters"), lambda _b: h.reset_filters(), lambda: h.filtering() > 0), tool("refresh", tr("library_refresh_button"), lambda _b: h.app.look_again())):
            second.addWidget(one)
        h.dock_notices(second)
        second.addSpacing(16)
        self.first: set[str] = set()
        bar = Painted(lambda p, r: p.fillRect(r, QColor(BACK)), height=178 if h.option("letters", True) else 138)
        column(16, first, 14, second, *((10, self.letters()) if h.option("letters", True) else ()), None, parent=bar)
        return bar

    def letters(self) -> QWidget:
        """The alphabet. A letter shows the games that begin with it, and pressed again all of them."""
        def one(ch):
            def paint(p, r, b):
                there = ch in self.first
                if b.on:
                    panel(p, QRectF(r.center().x() - 13, r.center().y() - 13, 26, 26), QColor(FIELD), 8)
                write(p, r, ch, 13.5, CYAN if b.on or b.near and there else PALE if there else DIM, bold=700, align=MIDDLE)
            return Press(paint, lambda: self.jump(ch), height=30, on=lambda: self.letter == ch)
        bar = Painted(lambda *_: None, height=30)
        row(180, *((one(ch), 1) for ch in LETTERS), 180, parent=bar)
        return bar

    @staticmethod
    def begins(game) -> str:
        ch = game.name.strip()[:1].upper()
        return ch if ch in LETTERS else "#"

    def jump(self, ch: str) -> None:
        self.letter = "" if self.letter == ch or ch not in self.first else ch
        self.fill()

    def love(self) -> None:
        self.loved = not self.loved
        self.fill()

    # ── the covers ──
    def fill(self, *_args) -> None:
        h, games = self.h, self.h.visible()
        if self.loved:
            games = [g for g in games if h.is_favorite(g)]
        self.first = {self.begins(g) for g in games}
        if self.letter not in self.first:
            self.letter = ""
        look = Look(width=162, ratio=4 / 3, gap=(24, 24), radius=0, foot=44, marks="")     # they have a place of their own on the card
        self.icons = {key: icon for key, _name, icon in h.sources()}
        sections = []
        searching = bool(h.library_panel.search.text()) or self.letter or self.loved or h.filtering()
        if not searching:                                # the few that were played lately, over everything
            last = [g for s in recently(h, games, look) for g in s.games][:10]
            if last and h.option("recent", True):
                sections.append(Section(tr("gui_recent_games"), last, Look(width=162, ratio=4 / 3, gap=(24, 24), radius=0, foot=44, row=True, marks=""), heading=44))
        if self.letter:
            games = [g for g in games if self.begins(g) == self.letter]
        sections += shelves(h, games, look, heading=44, title=tr("gui_all_games") if sections else "")
        self.wall.show_sections(sections)
        self.title.update()
        self.redraw()

    def heading(self, p, r, section, n, wall) -> None:
        write(p, r.adjusted(0, 0, 0, -8), section.title, 18, INK, bold=500)
        if section.look.row:
            for (name, live), x in zip((("chevron_left", wall.can_push(n)[0]), ("chevron_right", wall.can_push(n)[1])), (r.right() - 44, r.right() - 12), strict=True):
                at = QRectF(x - 14, r.top() + 4, 28, 28)
                sign(p, name, at.center(), 18, (CYAN if wall.over(at) else PALE) if live else DIM, 2.4)
                if live:
                    wall.hot(f"push:{n}:{-1 if name.endswith('left') else 1}", at)

    def card(self, c) -> None:
        p, box, foot = c.p, c.box, c.foot
        whole = box.united(foot)
        if c.state in ("install", "missing") and c.near < 1:
            p.fillRect(box, QColor(7, 10, 11, round(130 * (1 - c.near))))
        p.fillRect(foot, QColor(SIDE))
        if c.near > 0:                                   # its name comes up over the picture
            p.setOpacity(c.near)
            band = QRectF(box.left(), box.bottom() - 64, box.width(), 64)
            g = QLinearGradient(band.topLeft(), band.bottomLeft())
            g.setColorAt(0, QColor(0, 0, 0, 0))
            g.setColorAt(0.5, QColor(0, 0, 0, 205))
            g.setColorAt(1, QColor(0, 0, 0, 225))
            p.fillRect(band, g)
            write(p, band.adjusted(8, 24, -8, -4), c.game.name, 14, INK, bold=600, align=MIDDLE)
            p.setOpacity(1)
        badge = QRectF(box.right() - 38, box.top() + 5, 33, 33)
        panel(p, badge, QColor(7, 10, 11, 225), 9)
        source = self.h.source(c.game)
        if source == "playrax":
            brand(p, badge.adjusted(6, 6, -6, -6), CYAN)
        else:
            sign(p, self.icons.get(source, "puzzle"), badge.center(), 18, "#a5edfd", 2.0)
        loved = self.h.is_favorite(c.game)
        if loved:
            sign(p, "star_filled", QPointF(box.left() + 18, box.top() + 20), 17, LILAC)
        mark(p, QPointF(box.left() + 19, box.top() + (50 if loved else 21)), c.standing, 27, CYAN)
        go = QRectF(foot.right() - 47, foot.center().y() - 14, 28, 28)
        waiting = c.state in ("install", "progress", "update", "ext_update")
        fill = "#f97881" if c.state == "stop" else CYAN if waiting else GREEN
        panel(p, go, QColor(fill).lighter(118) if c.over(go) else QColor(fill), 14)
        sign(p, "stop" if c.state == "stop" else "download" if waiting else "play", go.center() + QPointF(0.5, 0), 14, SIDE, 3.0)
        c.hot("play", go)
        tune = QRectF(go.left() - 50, foot.center().y() - 15, 34, 30)
        sign(p, "sliders", tune.center(), 23, "#a5edfd" if c.over(tune) else PALE, 2.2)
        c.hot("menu", tune)
        if c.state == "progress":
            write(p, QRectF(foot.left() + 10, foot.top(), foot.width() - 110, foot.height()), self.h.action_text(c.game), 13, CYAN, bold=600)
        if c.near > 0:
            p.setOpacity(c.near)
            panel(p, whole.adjusted(0.5, 0.5, -0.5, -0.5), QColor(0, 0, 0, 0), 4, QColor("#a5edfd"), 1.4)
            p.setOpacity(1)

    def pressed(self, what: str, game) -> None:
        if what == "play":
            self.h.play(game)
        elif what == "menu":
            self.h.game_menu(game, QCursor.pos())
        elif what.startswith("push:"):
            _push, n, way = what.split(":")
            self.wall.push(int(n), int(way))


class GamePage(QWidget):
    """Two panels over the game's picture out of focus: what it is on the left, how it is installed on the right."""

    def __init__(self, h):
        super().__init__()
        self.h, self.sizes, self.tab, self.need = h, {}, 0, {}
        self.soft: dict = {}
        self.page = Canvas(h, self.paint, back=self.behind)
        column((self.page, 1), parent=self)

    def show_game(self, game) -> None:
        self.page.show_game(game)
        if game is not None and game.id not in self.sizes:
            self.sizes[game.id] = ""
            size_on_disk(self.h, game, lambda words, i=game.id: (self.sizes.__setitem__(i, words), self.page.viewport().update()), until=self)

    def behind(self, p, r) -> None:
        p.fillRect(r, QColor(BACK))
        game = self.page.game
        if game is None:
            return
        if game.id not in self.soft:                     # a few pixels of it, stretched: nothing but its colours
            self.soft = {game.id: None}

            def came(pix, i=game.id):
                if not pix.isNull():
                    from PySide6.QtCore import Qt
                    small = pix.scaledToWidth(24, Qt.TransformationMode.SmoothTransformation)
                    self.soft = {i: small.scaledToWidth(240, Qt.TransformationMode.SmoothTransformation)}
                    self.page.viewport().update()
            self.h.picture(game, "hero", 320, 180, came, until=self)
        pix = self.soft.get(game.id)
        if pix is not None:
            p.setOpacity(0.40)
            p.drawPixmap(r, pix, QRectF(pix.rect()))
            p.setOpacity(1)

    def paint(self, c) -> float:
        h, p, game = self.h, c.p, c.game
        if game is None:
            return 0
        for box, icon, run, tip in ((QRectF(16, 16, 44, 44), "chevron_left", h.show_home, tr("gui_library_label")),
                                    (QRectF(c.w - 116, 16, 44, 44), "sliders", lambda: h.open("properties", game), tr("gui_properties")),
                                    (QRectF(c.w - 60, 16, 44, 44), "more", lambda: h.game_menu(game, QCursor.pos(), include_play=False), tr("gui_more_word"))):
            panel(p, box, QColor(FIELD if c.over(box) else SIDE), 9)
            sign(p, icon, box.center(), 22, "#a5edfd" if c.over(box) else PALE, 2.4)
            c.hot(box, run, tip)
        two = c.w > 860
        half = (c.w - 48) / 2 if two else c.w - 32
        tall = max(640.0, c.h - 76 - 20, self.need.get(game.id, 0.0))
        left, right = QRectF(16, 76, half, tall), QRectF(32 + half, 76, half, tall) if two else QRectF(16, 92 + tall, half, tall)
        for box in (left, right):
            panel(p, box, QColor(7, 10, 11, 222), 16, QColor(FIELD), 3)
        self.about(c, left)
        self.install(c, right)
        return right.bottom() + 20

    def about(self, c, box) -> None:
        h, p, game = self.h, c.p, c.game
        art = QRectF(box.left() + 2, box.top() + 2, box.width() - 4, min(280.0, box.height() * 0.34))
        c.picture(art, "hero", radius=14)
        g = QLinearGradient(art.topLeft(), art.bottomLeft())
        g.setColorAt(0.2, QColor(7, 10, 11, 0))
        g.setColorAt(1.0, QColor(7, 10, 11, 255))
        p.fillRect(art.adjusted(0, 14, 0, 1), g)
        x, wide = box.left() + 70, box.width() - 140
        y = art.bottom() - 52
        write(p, QRectF(x, y, wide, 48), game.name, 34, INK, bold=500)
        loved = h.is_favorite(game)
        star = QRectF(box.right() - 58, box.top() + 16, 40, 40)
        panel(p, star, QColor(7, 10, 11, 215), 9)
        sign(p, "star_filled" if loved else "star", star.center(), 20, LILAC if loved else PALE)
        c.hot(star, lambda: (h.favorite(game), c.viewport().update()), tr("menu_unfavorite" if loved else "menu_favorite"))
        y += 62
        known = details(game)
        makers = ", ".join(known.get("developers", [])[:2])
        if makers:
            write(p, QRectF(x, y, wide, 22), makers, 15, SOFT)
            y += 30
        genres = known.get("genres", [])[:5]
        at = x
        for one in genres:
            chip = QRectF(at, y, breadth(one, 13) + 22, 26)
            if chip.right() > x + wide:
                break
            panel(p, chip, QColor(FIELD), 13)
            write(p, chip, one, 13, "#a5edfd", align=MIDDLE)
            at = chip.right() + 8
        y += 44 if genres else 0
        foot = box.bottom() - 212
        high = c.prose(QRectF(x, y, wide, 0), 15.5, INK, link=CYAN, heading="#ffffff", spacing=1.5, words=None if description(game) else tr("gui_no_data"))
        need = y + high + 230 - box.top()                # the panels are as tall as what is in them
        if self.need.get(game.id) != need:
            self.need = {game.id: need}
            c.viewport().update()
        for k, (icon, words) in enumerate((("clock", f"{tr('gui_last_played')}: {last_played(h, game)}"), ("refresh", f"{tr('gui_playtime')}: {played(game)}"))):
            sign(p, icon, QPointF(x + 12, foot + 18 + k * 32), 19, PALE)
            write(p, QRectF(x + 32, foot + 4 + k * 32, wide - 32, 28), words, 15, PALE)
        said = h.status_text(game) or (tr("gui_not_installed_word") if c.mode in ("install", "missing") else tr("gui_installed_word"))
        write(p, QRectF(x, foot + 74, wide, 28), said, 15, "#f8ae79" if c.mode in ("install", "missing") else GREEN)
        # One button, and what else there is behind the arrow.
        words = c.words.upper()
        go = QRectF(x, box.bottom() - 90, max(210.0, breadth(words, 15.5, 500) + 74), 42)
        arrow = QRectF(go.right() + 1, go.top(), 32, 42)
        fill = "#f97881" if c.mode == "stop" else DIM if c.mode in ("busy", "stopping", "disabled") else CYAN if c.mode in ("install", "progress", "update", "ext_update") else GREEN
        panel(p, go, QColor(FIELD) if 0 <= c.share else QColor(fill).lighter(112) if c.over(go) else QColor(fill), 4)
        if 0 <= c.share:
            panel(p, QRectF(go.left(), go.top(), go.width() * c.share, go.height()), QColor(CYAN), 4)
        ink = PALE if 0 <= c.share < 0.5 else BACK
        at = go.center().x() - (breadth(words, 15.5, 500) + 26) / 2
        sign(p, {"stop": "stop", "install": "download", "progress": "download", "update": "refresh", "ext_update": "refresh"}.get(c.mode, "play"), QPointF(at + 8, go.center().y()), 16, ink, 3.0)
        write(p, QRectF(at + 26, go.top(), go.right() - at - 30, 42), words, 15.5, ink, bold=500)
        c.hot(go, c.play)
        panel(p, arrow, QColor(fill).lighter(112) if c.over(arrow) else QColor(fill), 4)
        sign(p, "chevron_up", arrow.center(), 14, BACK, 2.8)
        c.hot(arrow, lambda: h.game_menu(game, QCursor.pos()), tr("gui_more_word"))

    def install(self, c, box) -> None:
        """Tabs along its top, and under them a line for each thing there is to know."""
        h, p, game = self.h, c.p, c.game
        known = details(game)
        folder, saved = h.app.library.install_folder(game), save_state(h, game)
        first = [(tr("gui_platform_label"), "Windows" if game.platform == "windows" else "Linux"), (tr("gui_library_label"), "Steam" if game.is_steam else "Playrax"),
                 (tr("gui_size_on_disk"), self.sizes.get(game.id) or "–"), (tr("save_caption"), saved[0] if saved is not None else ""),
                 (tr("gui_folder_word"), str(folder) if folder else "–")]
        second = [*((tr(k), ", ".join(known.get(n, []))) for n, k in (("developers", "gui_developer"), ("publishers", "gui_publisher"), ("genres", "gui_genres"),
                                                                     ("game_modes", "gui_game_modes"), ("player_perspectives", "gui_perspectives"), ("themes", "gui_themes"))), (tr("gui_released"), release_year(game))]
        tabs = [("info", tr("gui_install_info"), first), ("star", tr("gui_details_word"), second)]
        extra = h.tabs()
        widths = [breadth(words.upper(), 14, 500) + 62 for _i, words, _r in tabs] + [breadth(words.upper(), 14, 500) + 40 for words in extra]
        x = box.center().x() - (sum(widths) + 10 * (len(widths) - 1)) / 2
        for i, (icon, words, _rows) in enumerate(tabs):
            tab = QRectF(x, box.top() + 32, widths[i], 46)
            on = i == self.tab
            panel(p, tab, QColor(SIDE if on or c.over(tab) else BACK), 7)
            ink = "#a5edfd" if on else SOFT
            sign(p, icon, QPointF(tab.left() + 24, tab.center().y()), 16, ink, 2.2)
            write(p, tab.adjusted(42, 0, 0, 0), words.upper(), 14, ink, bold=500)
            c.hot(tab, lambda i=i: (setattr(self, "tab", i), c.viewport().update()))
            x = tab.right() + 10
        for k, words in enumerate(extra):
            tab = QRectF(x, box.top() + 32, widths[len(tabs) + k], 46)
            panel(p, tab, QColor(SIDE if c.over(tab) else BACK), 7)
            write(p, tab, words.upper(), 14, SOFT, bold=500, align=MIDDLE)
            c.hot(tab, lambda words=words: h.show_details(words))
            x = tab.right() + 10
        y, left, wide = box.top() + 96, box.left() + 68, box.width() - 136
        for title, value in tabs[self.tab][2]:
            if not value:
                continue
            at = QRectF(left + 12, y, wide - 24, 56)
            name = write(p, at, title + ":", 15.5, INK, bold=600)
            write(p, at.adjusted(name + 20, 0, 0, 0), value, 15.5, PALE, align=RIGHT)
            p.fillRect(QRectF(left, y + 56, wide, 1), QColor(FIELD))
            if folder is not None and value == str(folder):
                c.hot(at, lambda: h.window.open_path(folder), tr("gui_open_file_location"))
            y += 57
        more = QRectF(box.center().x() - 100, box.bottom() - 62, 200, 36)
        write(p, more, tr("gui_all_details"), 14, CYAN if c.over(more) else SOFT, align=MIDDLE)
        c.hot(more, lambda: h.show_details(""))
