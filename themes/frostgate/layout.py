"""Battle.net's window: big words along the top, a strip with a picture for every game, and the chosen one's art over all of the rest."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (MIDDLE, Covers, Go, Look, Painted, Press, Search, Section, across, breadth, clear, column, description, details, host,
                                last_played, lettering, panel, played, release_year, row, sign, tr, write)

BACK, BAR, GLASS, LINE = "#0f1116", "#15171e", "#1b1e27", "#2a2e3a"
INK, SOFT, FAINT, BLUE = "#ffffff", "#b4b8c4", "#7f8596", "#148eff"


def build(window, parent):
    return Frostgate(host(window), parent)


class Frostgate(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h = h
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(40, 14, 40, 30), back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.strip = Covers(h, card=self.small, margins=(20, 10, 60, 0), back=lambda p, r: p.fillRect(r, QColor("#111319")))
        self.strip.setFixedHeight(70)
        self.strip.opened.connect(h.open_game)
        self.strip.started.connect(h.play)
        self.strip.asked.connect(h.game_menu)
        self.page = GamePage(h)
        h.set_home(self.wall)
        h.set_game_page(self.page)
        column(self.top(), self.strip, (h.page_area, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        h.on("game_selected", lambda _game: self.redraw(), until=self)
        self.fill()
        first = h.selected()
        if first is not None:                            # it opens on a game, as the real one does
            h.open_game(first)

    def redraw(self) -> None:
        chosen = self.h.selected()
        self.strip.chosen = chosen.id if chosen is not None and self.h.looking_at in ("game", "details") else ""
        self.strip.viewport().update()
        for child in self.findChildren(Press):
            child.update()

    def top(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: (p.fillRect(r, QColor(BAR)), p.fillRect(QRectF(0, r.bottom() - 1, r.width(), 1), QColor(LINE))), height=62)

        def mark(p, r):
            m = QPointF(r.center().x() - 6, r.center().y())
            p.setBrush(Qt.BrushStyle.NoBrush)
            for turn in (0, 60, 120):                     # three rings through each other
                p.save()
                p.translate(m)
                p.rotate(turn)
                p.setPen(QPen(QColor("#3fb4ff"), 2.2))
                p.drawEllipse(QPointF(0, 0), 17, 7)
                p.restore()
            sign(p, "chevron_down", QPointF(r.right() - 10, r.center().y()), 11, SOFT, 2.4)
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}

        def main(button):
            h.menu(button, [*(entries[n][1:] for n in ("add", "logs") if n in entries), (tr("library_refresh_button"), h.app.look_again), None,
                            entries["settings"][1:], (tr("tray_quit"), h.app.request_quit)])
        logo = Press(lambda p, r, b: mark(p, r), None, width=64, height=61)
        logo.clicked.connect(lambda _=False: main(logo))

        def word(words, run, on=None):
            def paint(p, r, b):
                write(p, r, words.upper(), 15, INK if b.on or b.near else SOFT, bold=700, align=MIDDLE, spacing=0.4)
                if b.on:
                    p.fillRect(QRectF(r.left() + 12, r.bottom() - 3, r.width() - 24, 3), QColor(BLUE))
            return Press(paint, run, width=round(breadth(words.upper(), 15, 700, spacing=0.4)) + 34, height=61, on=on)

        def tool(icon, tip, run):
            def paint(p, r, b):
                if b.near:
                    panel(p, r, QColor(255, 255, 255, 20), 4)
                sign(p, icon, r.center(), 20, INK if b.near else SOFT, 1.8)
            return Press(paint, run, width=40, height=40, tip=tip)
        words = [word(tr("gui_home_word"), lambda: h.open_game(h.selected()), lambda: h.looking_at in ("game", "details")),
                 word(tr("gui_games_word"), h.show_home, lambda: h.at_home)]
        if "store" in entries:
            words.append(word(tr("gui_store_word"), entries["store"][2]))
        words.append(word(tr("themes_title"), lambda: h.open("theme_store")))
        words += [word(name, run, (lambda n=key: h.looking_at == n[5:])) for key, _icon, name, run in h.extension_entries() if key.startswith("page:")]
        search = Search(h, f"QLineEdit{{background:#0d0f14;border:1px solid {LINE};border-radius:4px;color:{INK};padding:0 10px 0 34px;font-size:13px;min-height:32px;}}"
                           f"QLineEdit:focus{{border-color:{BLUE};}}", icon_at=11)
        search.setFixedWidth(210)
        search.textEdited.connect(lambda _t: h.show_home())
        right = [tool(icon, words_, run) for key, icon, words_, run in h.extension_entries() if key.startswith("button:")]
        if "console" in entries:
            right.append(tool("gamepad", entries["console"][1], entries["console"][2]))
        right.append(tool("gear", tr("gui_settings"), entries["settings"][2]))
        line = row(12, logo, 10, *words, None, search, 10, *right, 6)
        h.dock_notices(line)
        line.addSpacing(18)
        column((line, 1), parent=bar)
        return bar

    def fill(self, *_args) -> None:
        h, games = self.h, self.h.visible()
        favorites = [g for g in games if h.is_favorite(g)]
        self.strip.show_sections([Section("", [*favorites, *(g for g in games if not h.is_favorite(g))], Look(width=50, ratio=1.0, gap=(12, 0), radius=9, row=True, icon=True), heading=0)])
        look = Look(width=290, ratio=0.5625, gap=(20, 20), radius=6, foot=64, grow=0.0)
        ready = [g for g in games if self.wall.state(g) not in ("install", "missing")]
        rest = [g for g in games if g not in ready]
        self.wall.show_sections([Section(tr("gui_installed_word"), ready, look, heading=54), Section(tr("gui_not_installed_word"), rest, look, heading=54)])
        self.redraw()

    def heading(self, p, r, section, _n, _wall) -> None:
        write(p, r, section.title, 21, INK, bold=700)

    def small(self, c) -> None:
        p, box = c.p, c.box
        if c.chosen:
            panel(p, box.adjusted(-3, -3, 3, 3), QColor(0, 0, 0, 0), 11, QColor(BLUE), 2.5)
        elif c.near:
            panel(p, box.adjusted(-2, -2, 2, 2), QColor(0, 0, 0, 0), 10, QColor(255, 255, 255, round(150 * c.near)), 1.5)
        if c.state in ("install", "missing"):
            panel(p, box, QColor(15, 17, 22, round(130 * (1 - c.near))), 9)
        if c.state == "stop":
            panel(p, QRectF(box.right() - 9, box.bottom() - 9, 12, 12), QColor("#3ddc84"), 6, QColor(BAR), 2)

    def card(self, c) -> None:
        p, box, foot = c.p, c.box, c.foot
        panel(p, QRectF(foot.left(), foot.top() - 6, foot.width(), foot.height() + 6), QColor(GLASS), 6)
        write(p, QRectF(foot.left() + 14, foot.top() + 11, foot.width() - 28, 20), c.game.name, 15, INK, bold=700)
        write(p, QRectF(foot.left() + 14, foot.top() + 33, foot.width() - 28, 18), self.h.action_text(c.game) + "  ·  " + last_played(self.h, c.game), 12, SOFT)
        if c.near:
            panel(p, QRectF(box.left(), box.top(), box.width(), box.height() + foot.height()), QColor(0, 0, 0, 0), 6, QColor(20, 142, 255, round(255 * c.near)), 2)


class GamePage(QWidget):
    """The art behind everything, the game's own lettering and what belongs to it on the left, and cards on the right."""

    def __init__(self, h):
        super().__init__()
        self.h, self.game, self.art, self.logo = h, None, None, None
        self.go = Go(h, self.paint_go, width=236, height=60)

        def link(icon, words, run):
            def paint(p, r, b):
                sign(p, icon, QPointF(10, r.center().y()), 17, INK if b.near else SOFT, 1.8)
                write(p, r.adjusted(30, 0, 0, 0), words, 14, INK if b.near else SOFT, bold=600)
            return Press(paint, run, width=250, height=32)

        def gear(p, r, b):
            panel(p, r, QColor("#2f9bff" if b.near else BLUE), 4)
            p.fillRect(QRectF(0, 6, 1, r.height() - 12), QColor(0, 0, 0, 70))
            sign(p, "gear", r.center(), 22, INK, 2.0)
        tune = Press(gear, None, width=48, height=60, tip=tr("gui_properties"))
        tune.clicked.connect(lambda _=False: h.game_menu(self.game, tune.mapToGlobal(tune.rect().topLeft()), include_play=False))
        self.links = column()
        self.link = link
        self.version = Painted(self.paint_version, height=62)
        self.version.setFixedWidth(286)
        left = column(190, self.links, None, self.version, 10, row(self.go, 2, tune), 40)
        self.cards = Painted(self.paint_cards)
        row(40, left, (self.cards, 1), 40, parent=self)
        h.watch(lambda _id: self.refresh(), until=self)

    def refresh(self) -> None:
        self.version.update()
        self.cards.update()

    def show_game(self, game) -> None:
        self.game, self.art, self.logo = game, None, None
        if game is None:
            return
        self.go.show_game(game)
        clear(self.links)
        h = self.h
        for icon, words, run in (*(("puzzle", t, lambda t=t: h.show_details(t)) for t in h.tabs()), ("info", tr("gui_details_word"), lambda: h.show_details("")),
                                 ("sliders", tr("gui_properties"), lambda: h.open("properties", self.game)), ("image", tr("gui_edit_artwork"), lambda: h.open("artwork", self.game))):
            self.links.addWidget(self.link(icon, words, run))
        self.fetch()
        self.update()
        self.refresh()

    def fetch(self) -> None:
        game = self.game
        if game is None or self.width() < 100:
            return

        def came(name, pix):
            if self.game is game:
                setattr(self, name, pix)
                self.update()
        dpr = self.devicePixelRatioF()
        self.h.picture(game, "hero", round(self.width() * dpr), round(self.height() * dpr), lambda pix: came("art", pix), until=self)
        self.h.picture(game, "logo", round(300 * dpr), round(140 * dpr), lambda pix: came("logo", pix), until=self)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fetch()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        p.fillRect(r, QColor(BACK))
        if self.art is not None and not self.art.isNull():
            size = self.art.deviceIndependentSize()
            scale = max(r.width() / size.width(), r.height() / size.height())
            wide, tall = size.width() * scale, size.height() * scale
            p.drawPixmap(QRectF((r.width() - wide) / 2, (r.height() - tall) * 0.3, wide, tall), self.art, QRectF(self.art.rect()))
        g = QLinearGradient(0, 0, r.width() * 0.62, 0)
        g.setColorAt(0, QColor(12, 14, 19, 236))
        g.setColorAt(0.45, QColor(12, 14, 19, 170))
        g.setColorAt(1, QColor(12, 14, 19, 0))
        p.fillRect(r, g)
        g = QLinearGradient(0, r.height() * 0.45, 0, r.height())
        g.setColorAt(0, QColor(12, 14, 19, 0))
        g.setColorAt(1, QColor(12, 14, 19, 225))
        p.fillRect(r, g)
        if self.game is None:
            return
        if self.logo is not None and not self.logo.isNull():
            size = self.logo.deviceIndependentSize()
            scale = min(270 / size.width(), 120 / size.height())
            p.drawPixmap(QRectF(40, 40 + (120 - size.height() * scale) / 2, size.width() * scale, size.height() * scale), self.logo, QRectF(self.logo.rect()))
        else:
            write(p, QRectF(40, 60, 420, 60), self.game.name, 34, INK, bold=800)

    def paint_version(self, p, r) -> None:
        if self.game is None:
            return
        write(p, QRectF(0, 0, r.width(), 18), tr("gui_version_word").upper(), 11, FAINT, bold=700, spacing=0.8)
        box = QRectF(0, 22, r.width(), 38)
        panel(p, box, QColor(21, 23, 30, 230), 4, QColor(LINE))
        write(p, box.adjusted(12, 0, -12, 0), self.h.status_text(self.game) or self.game.name, 14, INK, bold=500)

    def paint_go(self, p, r, b) -> None:
        fill = QColor("#e0483e" if b.mode == "stop" else "#2f9bff" if b.near else BLUE)
        panel(p, r, fill if b.isEnabled() else QColor("#33405a"), 4)
        if 0 <= b.share < 1:
            panel(p, r, QColor("#1c3a5e"), 4)
            panel(p, QRectF(0, 0, r.width() * b.share, r.height()), QColor(BLUE), 4)
        write(p, r, b.words, 21, INK, bold=700, align=MIDDLE)

    def paint_cards(self, p, r) -> None:
        """A large card and three small ones, where the real one has its news."""
        if self.game is None or r.width() < 420:
            return
        facts = details(self.game)
        wide = min(r.width() - 60, 760)
        x, foot = r.right() - wide, r.bottom() - 40
        gap = 16
        each = (wide - 2 * gap) / 3
        for i, (icon, title, value) in enumerate((("clock", tr("gui_playtime"), played(self.game)), ("refresh", tr("gui_last_played"), last_played(self.h, self.game)),
                                                  ("star", tr("gui_genres"), ", ".join(facts.get("genres", [])[:3]) or "–"))):
            box = QRectF(x + i * (each + gap), foot - 104, each, 104)
            panel(p, box, QColor(21, 23, 30, 226), 6, QColor(255, 255, 255, 18))
            sign(p, icon, QPointF(box.left() + 28, box.top() + 32), 20, "#5fb4ff", 1.9)
            write(p, QRectF(box.left() + 50, box.top() + 20, each - 60, 24), title, 13, SOFT, bold=600)
            write(p, QRectF(box.left() + 18, box.top() + 56, each - 32, 28), value, 17, INK, bold=700)
        words = description(self.game)
        if not words:
            return
        box = QRectF(x, foot - 104 - gap - 190, wide, 190)
        panel(p, box, QColor(21, 23, 30, 226), 6, QColor(255, 255, 255, 18))
        p.fillRect(QRectF(box.left(), box.top() + 6, 4, box.height() - 12), across(QRectF(0, box.top(), 1, box.height()), BLUE, "#0a5cc4", down=True))
        write(p, QRectF(box.left() + 24, box.top() + 16, wide - 48, 30), self.game.name, 20, INK, bold=700)
        year = " · ".join(t for t in (", ".join(facts.get("developers", [])[:2]), str(release_year(self.game) or "")) if t)
        write(p, QRectF(box.left() + 24, box.top() + 46, wide - 48, 22), year, 13, "#5fb4ff", bold=600)
        p.setFont(lettering(14))
        p.setPen(QColor(SOFT))
        p.drawText(QRectF(box.left() + 24, box.top() + 76, wide - 48, 98), Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignTop, _short(p, words, wide - 48, 98))


def _short(p, words: str, width: float, height: float) -> str:
    """As many words as there is room for."""
    words = " ".join(words.split())
    metrics = p.fontMetrics()
    fits = lambda text: metrics.boundingRect(0, 0, int(width), 10000, Qt.TextFlag.TextWordWrap, text).height() <= height     # noqa: E731
    if fits(words):
        return words
    parts = words.split(" ")
    low, high = 0, len(parts)
    while low < high:
        middle = (low + high + 1) // 2
        low, high = (middle, high) if fits(" ".join(parts[:middle]) + "…") else (low, middle - 1)
    return " ".join(parts[:low]) + "…"
