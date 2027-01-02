"""GOG Galaxy's window: a see-through column of views and bookmarks, a large heading, and covers shoulder to shoulder."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QLinearGradient
from PySide6.QtWidgets import QSlider, QWidget

from playrax.api import theme
from playrax.api.layout import (Canvas, Covers, Look, MenuLook, Painted, Press, Search, across, brand, breadth, column, description, details, host, last_played,
                                panel, played, recently, release_year, row, save_state, shelves, sign, size_on_disk, swap, tr, write)

INK, SOFT, FAINT, PINK, VIOLET = "#ffffff", "#c3bccd", "#8d859b", "#c06bff", "#7a3ff2"
MENU = MenuLook(back="#2a2338", line="#40384f", ink="#f4f0fa", soft="#a69bb8", hover="#3d3350", accent=PINK, on_accent="#1a1226", radius=6, round_rows=4, tick="box")


def build(window, parent):
    return Nebula(host(window), parent)


class Nebula(Painted):
    def __init__(self, h, parent):
        super().__init__(lambda p, _r: theme.paint_backdrop(p, self), parent)
        self.h, self.view, self.size = h, "all", h.remembered("size", 168)
        h.menu_look = MENU
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(32, 4, 32, 30))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(lambda _what, game: h.play(game))
        home = QWidget()
        column(self.header(), (self.wall, 1), parent=home)
        h.set_home(home)
        self.sizes: dict[str, str] = {}
        self.page = Canvas(h, self.game_page, back=lambda p, _r: theme.paint_backdrop(p, self.page.viewport()))
        h.set_game_page(Page(self))
        self.shelves = list(h.app.library.collections())
        self.left = self.side()
        self.line = row((self.left, 0), (h.page_area, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        self.fill()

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
            brand(p, QRectF(20, r.center().y() - 16, 32, 32), "#ffffff")
            write(p, QRectF(64, 0, 160, r.height()), "Playrax", 18, INK, bold=300, spacing=0.6)
        search = Search(h, "QLineEdit{background:rgba(255,255,255,0.08);border:none;border-radius:4px;color:#fff;padding:0 10px 0 36px;font-size:13px;min-height:34px;}"
                           "QLineEdit:focus{background:rgba(255,255,255,0.14);}", icon_at=12)
        search.textEdited.connect(lambda _t: h.show_home())
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        have = lambda name: [place(*entries[name], lambda: h.looking_at == name)] if name in entries else []            # noqa: E731
        shelves = [place("folder", name, lambda name=name: self.show_view("+" + name), lambda name=name: self.showing("+" + name), True) for name in self.shelves]

        def gear(p, r, b):
            sign(p, "gear", r.center(), 20, PINK if b.on else INK if b.near else SOFT)
        foot = row(16, Press(gear, entries["settings"][2], width=36, height=36, tip=tr("gui_settings"), on=lambda: h.looking_at == "settings"), 4)
        if "add" in entries:
            def plus(p, r, b):
                panel(p, r, QColor(255, 255, 255, 34 if b.near else 18), 4)
                write(p, r.adjusted(34, 0, 0, 0), entries["add"][1], 13, INK, bold=500)
                sign(p, "plus", QPointF(18, r.center().y()), 14, INK, 2.4)
            foot.addWidget(Press(plus, entries["add"][2], height=36), 1)
        foot.addSpacing(16)
        column(Painted(mark, height=70), row(16, (search, 1), 16), 6, caption(tr("gui_library_label")),
               *(place(icon, words, lambda key=key: self.show_view(key), lambda key=key: self.showing(key)) for key, icon, words in self.views()),
               *([caption(tr("gui_collections")), *shelves] if shelves else []), caption(tr("gui_more_word")), *have("store"), *have("console"), *have("logs"),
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

        def narrow(p, r, b):
            many = h.filtering()
            if b.near or many:
                panel(p, r, QColor(255, 255, 255, 24), 4)
            sign(p, "filter", r.center(), 18, PINK if many else INK if b.near else SOFT, 1.8)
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
        filters = Press(narrow, None, width=38, height=36, tip=tr("gui_filter_panel_title"))
        filters.clicked.connect(lambda _=False: h.filter_menu(filters, sort=False))
        line = row(32, (self.title, 1), size, 12, tool("sort", tr("sort_title"), lambda b: h.menu(b, h.order_rows())), filters, 10)
        h.dock_notices(line)
        line.addSpacing(24)
        column(None, line, None, parent=bar)
        return bar

    def resize_covers(self, size: int) -> None:
        self.size = size
        self.h.remember("size", size)
        self.fill()

    def fill(self, *_args) -> None:
        h, games = self.h, self.h.visible()
        names = list(h.app.library.collections())
        if names != self.shelves:                      # one more, one less, or another name for it
            self.shelves = names
            self.left = swap(self.line, self.left, self.side())
            if self.view[:1] == "+" and self.view[1:] not in names:
                self.view = "all"
        names = bool(h.option("names", False))
        look = Look(width=self.size, ratio=1.42, gap=(12, 12), radius=3, grey=False, grow=0.0, foot=30.0 if names else 0.0)
        self.wall.empty = tr("recent_none") if self.view == "recent" else True
        if self.view == "recent":                        # wide ones, by when they were played: another page, and not the same one sorted
            self.wall.show_sections(recently(h, games, Look(width=max(250, self.size * 1.9), ratio=0.47, gap=(14, 16), radius=3, foot=0), heading=48))
            self.title.update()
            self.redraw()
            return
        if self.view == "favorites":
            games = [g for g in games if h.is_favorite(g)]
        elif self.view == "ready":
            games = [g for g in games if h.app.is_here(g)]
        elif self.view.startswith("+"):
            games = h.collections().get(self.view[1:], [])
        self.wall.show_sections(shelves(h, games, look, heading=48))
        self.title.update()
        self.redraw()

    def heading(self, p, r, section, _n, _wall) -> None:
        write(p, r, section.title, 16, SOFT, bold=500)

    def card(self, c) -> None:
        p, box = c.p, c.box
        if c.foot.height():
            write(p, c.foot.adjusted(2, 4, -2, -4), c.game.name, 13, INK, bold=500)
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

    # ── a game ──
    def measure(self, game) -> None:
        if game is not None and game.id not in self.sizes:
            self.sizes[game.id] = ""
            size_on_disk(self.h, game, lambda words, i=game.id: (self.sizes.__setitem__(i, words), self.page.viewport().update()), until=self)

    def game_page(self, c) -> float:
        h, p, game = self.h, c.p, c.game
        if game is None:
            return 0
        # Its picture over the whole top of the page, going over into the window.
        top = QRectF(0, 0, c.w, min(640.0, max(420.0, c.h * 0.66)))
        layer = Fade.over(c, top)
        if layer is not None:
            p.drawPixmap(top.topLeft(), layer)
        left, wide = 48.0, c.w - 96
        cover = QRectF(left, 74, 216, 307)
        for i in range(12):
            panel(p, cover.adjusted(-i, -i + 4, i, i + 4), QColor(0, 0, 0, 9), 6)
        if not c.picture(cover, "cover", radius=4, up=0.5):
            panel(p, cover, QColor("#3a2f52"), 4)
        back = QRectF(left - 8, 22, 116, 32)
        ink = INK if c.over(back) else SOFT
        sign(p, "chevron_left", QPointF(back.left() + 12, back.center().y()), 16, ink, 2.2)
        write(p, back.adjusted(26, 0, 0, 0), tr("gui_library_label"), 13.5, ink)
        c.hot(back, h.show_home)
        x, room = cover.right() + 36, wide - 252
        write(p, QRectF(x, 112, room, 60), game.name, 42, INK, bold=300)
        known = details(game)
        write(p, QRectF(x, 170, room, 24), "   ·   ".join(filter(None, (", ".join(known.get("developers", [])[:2]), release_year(game), ", ".join(known.get("genres", [])[:3])))), 14, SOFT)
        # Play, with the rest of what can be done behind an arrow.
        go, arrow = QRectF(x, 222, 218, 48), QRectF(x + 219, 222, 40, 48)
        stop = c.mode in ("stop", "stopping", "busy")
        fill = QColor("#4a4060") if stop else across(go, "#d79bff" if c.over(go) else "#b45cff", "#8a48ff" if c.over(go) else "#7a3ff2")
        panel(p, go, fill if c.share < 0 else QColor("#3d3350"), 4)
        if 0 <= c.share:
            panel(p, QRectF(go.left(), go.top(), go.width() * c.share, go.height()), across(go, "#b45cff", "#7a3ff2"), 4)
        icon = {"stop": "stop", "install": "download", "progress": "download", "update": "refresh", "ext_update": "refresh"}.get(c.mode, "play")
        at = go.center().x() - (breadth(c.words, 16, 600) + 28) / 2
        sign(p, icon, QPointF(at + 8, go.center().y()), 17, INK, 2.8)
        write(p, QRectF(at + 28, go.top(), go.right() - at - 32, go.height()), c.words, 16, INK, bold=600)
        c.hot(go, c.play, h.status_text(game))
        panel(p, arrow, QColor("#9a5cff" if c.over(arrow) else "#6a34d8"), 4)
        sign(p, "chevron_down", arrow.center(), 15, INK, 2.4)
        c.hot(arrow, lambda: h.game_menu(game, QCursor.pos(), include_play=False), tr("gui_more_word"))
        at, loved = arrow.right() + 12, h.is_favorite(game)
        for icon, run, tip in (("star_filled" if loved else "star", lambda: (h.favorite(game), c.viewport().update()), tr("menu_unfavorite" if loved else "menu_favorite")),
                               ("sliders", lambda: h.open("properties", game), tr("gui_properties")), ("pencil", lambda: h.open("description", game), tr("gui_edit_metadata"))):
            b = QRectF(at, 222, 48, 48)
            panel(p, b, QColor(255, 255, 255, 46 if c.over(b) else 22), 4)
            sign(p, icon, b.center(), 19, PINK if icon == "star_filled" else INK)
            c.hot(b, run, tip)
            at += 56
        # What there is to know, on glass.
        y, gap = 306.0, 12.0
        facts = [("clock", tr("gui_playtime"), played(game)), ("refresh", tr("gui_last_played"), last_played(h, game)), ("disk", tr("gui_size_on_disk"), self.sizes.get(game.id) or "–")]
        saved = save_state(h, game)
        if saved is not None and (room - gap * 3) / 4 > 150:
            facts.append(("cloud", tr("save_caption"), saved[0]))
        each = min(236.0, (room - gap * (len(facts) - 1)) / len(facts))
        for k, (icon, title, value) in enumerate(facts):
            b = QRectF(x + k * (each + gap), y, each, 75)
            panel(p, b, QColor(255, 255, 255, 20), 4)
            sign(p, icon, QPointF(b.left() + 26, b.center().y()), 20, saved[1] if icon == "cloud" else PINK)
            write(p, QRectF(b.left() + 50, b.top() + 15, each - 56, 18), title.upper(), 10.5, SOFT, bold=600, spacing=0.8)
            write(p, QRectF(b.left() + 50, b.top() + 34, each - 56, 26), value, 17, INK)
        # Its tabs: this page, and those extensions have.
        y, at = 424.0, left
        for name in ("", *h.tabs(), "*"):
            words = tr("gui_tab_overview") if not name else tr("gui_all_details") if name == "*" else name
            b = QRectF(at, y, breadth(words, 14, 600) + 4, 40)
            write(p, b, words, 14, INK if not name or c.over(b) else SOFT, bold=600 if not name else 500)
            if not name:
                p.fillRect(QRectF(b.left(), b.bottom() - 2, b.width() - 2, 2), QColor(PINK))
            else:
                c.hot(b, lambda name=name: h.show_details("" if name == "*" else name))
            at += b.width() + 30
        p.fillRect(QRectF(left, y + 40, wide, 1), QColor(255, 255, 255, 26))
        y += 66
        two = wide > 760
        side = 330.0 if two else wide
        text = wide - side - 48 if two else wide
        write(p, QRectF(left, y, text, 26), tr("gui_about_this_game"), 18, INK, bold=300)
        foot = y + 38 + c.prose(QRectF(left, y + 38, text, 0), 14.5, "#d8d0e4", link=PINK, heading=INK, spacing=1.6, words=None if description(game) else tr("gui_no_data"))
        x, y = (left + text + 48, y) if two else (left, foot + 30)
        rows = [(tr("gui_platform_label"), "Windows" if game.platform == "windows" else "Linux"), (tr("gui_library_label"), "Steam" if game.is_steam else "Playrax"),
                *((tr(k), ", ".join(known.get(n, []))) for n, k in (("developers", "gui_developer"), ("publishers", "gui_publisher"), ("genres", "gui_genres"),
                                                                   ("game_modes", "gui_game_modes"), ("themes", "gui_themes"))), (tr("gui_released"), release_year(game))]
        for title, value in rows:
            if value:
                write(p, QRectF(x, y, 118, 26), title, 13, FAINT)
                y += max(26.0, c.para(QRectF(x + 124, y + 3, side - 124, 0), value, 13, "#e8e2f2")) + 8
        return max(foot, y) + 40


class Page(QWidget):
    """The game's page, which the window asks to show one."""

    def __init__(self, window):
        super().__init__()
        self.window_ = window
        column((window.page, 1), parent=self)

    def show_game(self, game) -> None:
        self.window_.page.show_game(game)
        self.window_.measure(game)


class Fade:
    """A picture that goes over into whatever is behind it, made once for each size."""

    kept: dict = {}

    @classmethod
    def over(cls, c, box):
        from PySide6.QtGui import QPainter, QPixmap
        dpr = c.devicePixelRatioF()
        key = (c.game.id, round(box.width()), round(box.height()), dpr)
        if key in cls.kept:
            return cls.kept[key]
        layer = QPixmap(round(box.width() * dpr), round(box.height() * dpr))
        layer.setDevicePixelRatio(dpr)
        layer.fill(Qt.GlobalColor.transparent)
        q, mine = QPainter(layer), c.p
        q.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        c.p = q
        there = c.picture(box, "hero")
        c.p = mine
        if there:
            q.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
            for start, end, stops in ((box.topLeft(), box.bottomLeft(), ((0.0, 150), (0.45, 120), (1.0, 0))),):
                g = QLinearGradient(start, end)
                for stop, share in stops:
                    g.setColorAt(stop, QColor(0, 0, 0, share))
                q.fillRect(box, g)
        q.end()
        if not there or c._came:                       # it is not here yet, or still coming in
            return layer if there else None
        cls.kept.clear()
        cls.kept[key] = layer
        return layer
