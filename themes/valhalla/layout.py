"""Heroic's window: places down the side, a search and the covers with their buttons under them, and a page of its own for a game."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient
from PySide6.QtWidgets import QLabel, QScrollArea, QWidget

from playrax.api.layout import (MIDDLE, Covers, Go, Look, Painted, Press, Search, Section, across, breadth, clear, column, description, details, host,
                                last_played, panel, played, release_year, row, sign, tr, write)

BACK, SIDE, FIELD, LINE = "#0a1012", "#151c1f", "#1a2326", "#2a3639"
INK, SOFT, CYAN, GREEN, LILAC = "#f3f7f8", "#a6acad", "#39d9f9", "#12d18e", "#b39cf5"
ORDER = {"name": "sort_name", "recent": "sort_recent", "playtime": "sort_playtime"}


def build(window, parent):
    return Valhalla(host(window), parent)


class Valhalla(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h = h
        self.big = True
        self.wall = Covers(h, card=self.card, margins=(20, 6, 20, 24), back=lambda p, r: p.fillRect(r, QColor(BACK)))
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
        h.on("page_changed", lambda _key: [b.update() for b in self.findChildren(Press)], until=self)
        self.fill()

    # ── down the side ──
    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: p.fillRect(r, QColor(SIDE)), width=216)

        def place(icon, words, run, on=None):
            def paint(p, r, b):
                if b.on:
                    p.fillRect(r, QColor("#0a1012"))
                    p.fillRect(QRectF(0, 0, 3, r.height()), QColor(CYAN))
                ink = CYAN if b.on else INK if b.near else SOFT
                sign(p, icon, QPointF(26, r.center().y()), 18, ink, 1.9)
                write(p, r.adjusted(48, 0, -8, 0), words, 14, ink, bold=600 if b.on else 500)
            return Press(paint, run, height=33, on=on)

        def rule():
            return Painted(lambda p, r: p.fillRect(QRectF(14, 6, r.width() - 28, 1), QColor(LINE)), height=13)

        def mark(p, r):
            m = QPointF(r.center().x(), r.center().y() + 4)
            panel(p, QRectF(m.x() - 21, m.y() - 21, 42, 42), across(QRectF(m.x() - 21, 0, 42, 1), "#39d9f9", "#2d78f0"), 12)
            sign(p, "gamepad", m, 25, "#07131a", 2.2)
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        have = lambda name, icon=None: [place(icon or entries[name][0], *entries[name][1:])] if name in entries else []      # noqa: E731
        parts = [Painted(mark, height=74),
                 place("gamepad", tr("gui_library_label"), h.show_home, lambda: h.looking_at in ("home", "game", "details")),
                 *have("store", "bag"), rule(), place("gear", tr("gui_settings"), entries["settings"][2]),
                 place("wine", tr("settings_proton"), lambda: h.open("settings", "runners")),
                 place("palette", tr("themes_title"), lambda: h.open("theme_store")), *have("console"), *have("add"), *have("logs")]
        others = h.extension_entries()
        if others:
            parts += [rule(), *(place(icon, words, run, (lambda n=name: h.looking_at == n[5:]) if name.startswith("page:") else None)
                                for name, icon, words, run in others)]

        def foot(p, r):
            write(p, r.adjusted(16, 0, 0, 0), "Playrax", 12, SOFT)
            write(p, r.adjusted(16 + breadth("Playrax ", 12), 0, 0, 0), h.version, 12, INK, bold=True)
        column(*parts, None, Painted(foot, height=40), parent=box)
        return box

    # ── over the covers ──
    def header(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: p.fillRect(r, QColor(BACK)), height=118)
        search = Search(h, f"QLineEdit{{background:{FIELD};border:1px solid transparent;border-radius:8px;color:{INK};padding:0 12px 0 44px;font-size:14px;"
                           f"min-height:40px;}}QLineEdit:focus{{border-color:{CYAN};}}", words=tr("gui_search_placeholder"), icon_at=16, icon_size=16)
        search.setMaximumWidth(520)

        def split(words, run):
            wide = round(breadth(words, 13, 600)) + 74

            def paint(p, r, b):
                panel(p, r, QColor("#243034" if b.near else FIELD), 8)
                write(p, QRectF(0, 0, r.width() - 34, r.height()), words, 13, INK, bold=600, align=MIDDLE)
                p.fillRect(QRectF(r.right() - 34, 9, 1, r.height() - 18), QColor(LINE))
                sign(p, "chevron_down", QPointF(r.right() - 17, r.center().y()), 13, INK, 2.4)
            button = Press(paint, None, width=wide, height=40)
            button.clicked.connect(lambda _=False: run(button))
            return button

        def groups(button):
            found = h.collections()
            h.menu(button, [(tr("gui_all_games"), lambda: self.only(None)), *((name, lambda name=name: self.only(name)) for name in found)] +
                   ([] if found else [(tr("collections_empty"), lambda: None)]))
        self.group = None

        def count(p, r):
            words = self.group if self.group not in (None, "*") else tr("gui_favorites" if self.group else "gui_all_games")
            x = write(p, r, words, 16, INK, bold=600) + 12
            number = str(sum(len(s.games) for s in self.wall.sections))
            chip = QRectF(x, r.center().y() - 12, breadth(number, 13, 600) + 20, 24)
            panel(p, chip, QColor("#26343a"), 6)
            write(p, chip, number, 13, INK, bold=600, align=MIDDLE)
        self.count = Painted(count, height=36)

        def pill(p, r, b):
            panel(p, r, across(r, "#5fe9ff" if b.near else "#39d9f9", "#8fb4ff"), r.height() / 2)
            write(p, r, tr("gui_add_game").upper(), 12, "#07131a", bold=700, align=MIDDLE)
        entries = {name: run for name, _icon, _words, run in h.entries()}

        def tool(name, tip, run, on=None):
            return Press(lambda p, r, b: sign(p, name, r.center(), 18, CYAN if b.near or b.on else INK, 1.9), run, width=36, height=34, tip=tip, on=on)
        order = tool("sort", tr("sort_title"), None)
        order.clicked.connect(lambda _=False: h.menu(order, [(("✓  " if h.sort == k else "     ") + tr(w), lambda k=k: h.set_sort(k)) for k, w in ORDER.items()]))
        first = row(20, (search, 3), (Painted(lambda *_: None), 1), split(tr("gui_collections"), groups), 10, split(tr("gui_filter_word"), lambda _b: h.toggle_filters()), 12)
        h.dock_notices(first)
        first.addSpacing(18)
        add = [Press(pill, entries["add"], width=round(breadth(tr("gui_add_game").upper(), 12, 700)) + 34, height=30)] if "add" in entries else []
        second = row(20, self.count, *add, None, tool("grid", tr("gui_size_word"), self.resize_cards), order,
                     tool("star", tr("filter_favorites_only"), lambda: self.only("*"), lambda: self.group == "*"), tool("refresh", tr("library_refresh_button"), h.app.look_again), 14)
        column(16, first, 10, second, 6, parent=bar)
        return bar

    def resize_cards(self) -> None:
        self.big = not self.big
        self.fill()

    def only(self, group: str | None) -> None:
        self.group = None if group == self.group else group
        self.fill()

    def fill(self, *_args) -> None:
        games = self.h.visible()
        if self.group == "*":
            games = [g for g in games if self.h.is_favorite(g)]
        elif self.group:
            games = self.h.collections().get(self.group, [])
        look = Look(width=168 if self.big else 124, ratio=4 / 3, gap=(18, 18), radius=8, foot=40, grey=True)
        self.wall.show_sections([Section("", games, look, heading=0)])
        words = self.group if self.group not in (None, "*") else tr("gui_favorites" if self.group else "gui_all_games")
        self.count.setFixedWidth(round(min(420.0, breadth(words, 16, 600) + breadth(str(len(games)), 13, 600) + 54)))
        self.count.update()

    def card(self, c) -> None:
        p, box, foot = c.p, c.box, c.foot
        # The picture goes over into the strip with the buttons, as one card.
        whole = QRectF(box.left(), box.bottom() - 9, box.width(), foot.height() + 9)
        p.save()
        p.setClipRect(QRectF(box.left(), box.bottom(), box.width(), foot.height()))
        panel(p, whole, QColor("#10181a"), 8)
        p.restore()
        badge = QRectF(box.right() - 33, box.top() + 7, 26, 26)
        panel(p, badge, QColor(10, 16, 18, 215), 6, QColor(255, 255, 255, 60))
        sign(p, "globe" if c.game.is_steam else "puzzle" if c.game.is_extension else "folder", badge.center(), 15, INK)
        if self.h.is_favorite(c.game):
            sign(p, "heart", QPointF(box.left() + 18, box.top() + 19), 18, "#ff6b81", 2.4)
        x, y = foot.right() - 22, foot.center().y() + 1
        go = QRectF(x - 15, y - 15, 30, 30)
        lit = c.over(go)
        if c.state in ("install", "missing"):
            sign(p, "download", go.center(), 20, CYAN if lit else INK, 2.2)
        else:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor({"stop": "#ff5c6c", "progress": CYAN}.get(c.state, "#2ae5a3" if lit else GREEN)))
            p.drawEllipse(go.center(), 12, 12)
            sign(p, "stop" if c.state == "stop" else "close" if c.state == "progress" else "play", go.center(), 13, "#07131a", 3.0)
        c.hot("play", go)
        tune = QRectF(x - 50, y - 14, 28, 28)
        sign(p, "sliders", tune.center(), 18, CYAN if c.over(tune) else INK, 2.0)
        c.hot("tune", tune)
        if c.state in ("update", "ext_update"):
            sign(p, "refresh", QPointF(x - 72, y), 18, CYAN, 2.4)
            c.hot("play", QRectF(x - 86, y - 14, 28, 28))
        if c.near > 0:
            band = QRectF(box.left(), box.bottom() - 54, box.width(), 54)
            g = QLinearGradient(band.topLeft(), band.bottomLeft())
            g.setColorAt(0, QColor(10, 16, 18, 0))
            g.setColorAt(1, QColor(10, 16, 18, round(235 * c.near)))
            p.fillRect(band, g)
            p.setOpacity(c.near)
            write(p, band.adjusted(10, 20, -8, -4), c.game.name, 14, INK, bold=700)
            p.setOpacity(1)
        if c.chosen or c.near:
            line = QColor(CYAN)
            line.setAlphaF(1.0 if c.chosen else 0.5 * c.near)
            panel(p, QRectF(box.left(), box.top(), box.width(), box.height() + foot.height()).adjusted(0.5, 0.5, -0.5, -0.5), QColor(0, 0, 0, 0), 8, line)

    def pressed(self, what: str, game) -> None:
        if what == "play":
            self.h.play(game)
        elif what == "tune":
            self.h.open("properties", game)


class GamePage(QWidget):
    """The cover fading out to the left, and everything there is to say and do to the right."""

    def __init__(self, h):
        super().__init__()
        self.h, self.game, self.picture = h, None, None
        self.about = QLabel()
        self.about.setWordWrap(True)
        self.about.setTextFormat(Qt.TextFormat.PlainText)
        self.about.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.about.setStyleSheet(f"color:{INK};font-size:15px;background:transparent;padding-right:10px;")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(self.about)
        scroll.setMaximumHeight(170)
        scroll.setStyleSheet("QScrollArea,QScrollArea>QWidget>QWidget{background:transparent;border:none;}")
        self.go = Go(h, self.paint_go, width=440, height=44)

        def back(p, r, b):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#8ff0ff" if b.near else CYAN))
            p.drawEllipse(r.center(), 17, 17)
            sign(p, "chevron_left", r.center() - QPointF(1, 0), 20, "#07131a", 3.0)

        def square(name, run, tip):
            def paint(p, r, b):
                panel(p, r, QColor("#2f3d42" if b.near else "#1f2a2e"), 8)
                sign(p, name, r.center(), 19, INK, 2.0)
            button = Press(paint, None, width=40, height=40, tip=tip)
            button.clicked.connect(lambda _=False: run(button))
            return button
        tune = square("sliders", lambda _b: h.open("properties", self.game), tr("gui_properties"))
        more = square("more", lambda b: h.game_menu(self.game, b.mapToGlobal(b.rect().bottomLeft()), include_play=False), tr("gui_more_word"))
        art = square("image", lambda _b: h.open("artwork", self.game), tr("gui_edit_artwork"))
        self.head = Painted(self.paint_head, height=150)
        self.facts = Painted(self.paint_facts, height=170)
        self.links = row()
        right = column(row((self.head, 1), (column(row(art, 8, tune, 8, more), None), 0)), 10, scroll, 14, self.facts, 12, self.go, 14, self.links, None)
        row((column(14, row(14, Press(back, h.show_home, width=40, height=40, tip=tr("gui_library_label")), None), None), 47), (column(34, (right, 1)), 53), 30, parent=self)
        h.watch(lambda _id: self.facts.update(), until=self)

    def show_game(self, game) -> None:
        self.game, self.picture = game, None
        if game is None:
            return
        words = description(game)
        self.about.setText(words)
        self.go.show_game(game)
        clear(self.links)
        for title in [tr("gui_details_word"), *self.h.tabs()]:
            def paint(p, r, b, title=title):
                write(p, r, title, 14, INK if b.near else CYAN, bold=600)
            self.links.addWidget(Press(paint, lambda title=title: self.h.show_details(title), width=round(breadth(title, 14, 600)) + 26, height=28))
        self.links.addStretch(1)
        self.fetch()
        self.update()
        self.head.update()
        self.facts.update()

    def fetch(self) -> None:
        if self.game is not None and self.width() > 100:
            game = self.game

            def came(pix):
                if self.game is game:
                    self.picture = pix
                    self.update()
            self.h.picture(game, "cover", round(self.width() * 0.47 * self.devicePixelRatioF()), round(self.height() * self.devicePixelRatioF()), came, until=self)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fetch()

    def paintEvent(self, _):
        from PySide6.QtGui import QPainter
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        r = QRectF(self.rect())
        p.fillRect(r, QColor(BACK))
        if self.picture is not None and not self.picture.isNull():
            size = self.picture.deviceIndependentSize()
            left = QRectF(0, 0, r.width() * 0.47, r.height())
            scale = max(left.width() / size.width(), left.height() / size.height())
            wide, tall = size.width() * scale, size.height() * scale
            p.save()
            p.setClipRect(left)
            p.drawPixmap(QRectF((left.width() - wide) / 2, (left.height() - tall) / 2, wide, tall), self.picture, QRectF(self.picture.rect()))
            p.restore()
            g = QLinearGradient(left.width() * 0.42, 0, left.width(), 0)
            g.setColorAt(0, QColor(10, 16, 18, 0))
            g.setColorAt(1, QColor(BACK))
            p.fillRect(left.adjusted(0, 0, 1, 0), g)

    def paint_head(self, p, r) -> None:
        if self.game is None:
            return
        write(p, QRectF(0, 0, r.width(), 46), self.game.name, 32, INK, bold=500)
        facts, x = details(self.game), 0.0
        for genre in facts.get("genres", [])[:5]:
            chip = QRectF(x, 54, breadth(genre, 13, 600) + 20, 26)
            if chip.right() > r.width():
                break
            panel(p, chip, QColor(LILAC), 6)
            write(p, chip, genre, 13, "#1a1030", bold=600, align=MIDDLE)
            x = chip.right() + 8
        write(p, QRectF(0, 94, r.width(), 24), ", ".join(facts.get("developers", [])[:3]), 15, INK)
        year = release_year(self.game)
        if year:
            write(p, QRectF(0, 118, r.width(), 24), f"{tr('gui_released')}: {year}", 15, INK)

    def paint_facts(self, p, r) -> None:
        if self.game is None:
            return
        from_ = tr("filter_extensions") if self.game.is_extension else "Steam" if self.game.is_steam else "Playrax"
        for i, (icon, words, ink) in enumerate((("folder", f"{tr('gui_library_label')}: {from_}", INK), ("star", f"{tr('gui_last_played')}: {last_played(self.h, self.game)}", INK),
                                                ("clock", f"{tr('gui_playtime')}: {played(self.game)}", INK))):
            sign(p, icon, QPointF(10, 14 + i * 30), 18, CYAN, 2.0)
            write(p, QRectF(30, i * 30, r.width() - 30, 28), words, 15, ink, bold=500)
        state = self.h.status_text(self.game) or tr("gui_ready_word" if self.go.mode in ("play", "stop") else "gui_not_installed_word")
        write(p, QRectF(0, r.height() - 40, r.width(), 28), state, 15, "#f0b429")

    def paint_go(self, p, r, b) -> None:
        if b.mode == "stop":
            panel(p, r, QColor("#ff7482" if b.near else "#ff5c6c"), 6)
        else:
            panel(p, r, across(r, "#5fe9ff" if b.near else "#39d9f9", "#9fb0ff"), 6)
        if 0 <= b.share < 1:
            panel(p, r, QColor("#1f2a2e"), 6)
            panel(p, QRectF(0, 0, r.width() * b.share, r.height()), across(r, "#39d9f9", "#9fb0ff"), 6)
        wide = breadth(b.words.upper(), 15, 700)
        x = (r.width() - wide - 26) / 2
        sign(p, "stop" if b.mode == "stop" else "download" if b.mode in ("install", "progress") else "play", QPointF(x + 8, r.center().y()), 16, "#07131a", 2.8)
        write(p, QRectF(x + 26, 0, wide + 6, r.height()), b.words.upper(), 15, "#07131a", bold=700)
