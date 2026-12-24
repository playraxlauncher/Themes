"""The itch app's window: near-black, a narrow column of places, and a row of small pictures for every collection."""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (MIDDLE, Covers, Look, MenuLook, Painted, Press, Search, Section, brand, breadth, column, host, last_played, panel, recently,
                                row, shelves, sign, tr, write)

BACK, SIDE, FIELD, LINE = "#151515", "#0f0f0f", "#2b2a2a", "#383434"
INK, SOFT, FAINT, RED = "#ffffff", "#b9b9b9", "#868686", "#fa5c5c"

MENU = MenuLook(back="#262424", line="#443f3f", ink=INK, soft="#a09a9a", hover="#3a3636", accent=RED, on_accent=INK, radius=3, round_rows=2, tick="box")


def build(window, parent):
    return Bazaar(host(window), parent)


class Bazaar(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h, self.place_ = h, "collections"
        h.menu_look = MENU
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(26, 10, 26, 30), back=lambda p, r: p.fillRect(r, QColor(BACK)))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        home = Painted(lambda p, r: p.fillRect(r, QColor(BACK)))
        column(self.header(), (self.wall, 1), parent=home)
        h.set_home(home)
        row((self.side(), 0), (h.page_area, 1), parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.redraw(), until=self)
        h.on("game_stopped", lambda *_: self.redraw(), until=self)
        self.fill()

    def redraw(self) -> None:
        for child in self.findChildren(Press):
            child.update()
        self.address.update()

    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: p.fillRect(r, QColor(SIDE)), width=216)

        def place(icon, words, run, on=None):
            def paint(p, r, b):
                ink = INK if b.on or b.near else FAINT
                sign(p, icon, QPointF(30, r.center().y()), 19, ink, 2.0)
                write(p, r.adjusted(54, 0, -10, 0), words, 15, ink, bold=700 if b.on else 500)
                if b.on:
                    p.fillRect(QRectF(0, 6, 3, r.height() - 12), QColor(RED))
            return Press(paint, run, height=40, on=on)

        def mark(p, r):
            brand(p, QRectF(36, r.center().y() - 20, 40, 40), RED)
            write(p, QRectF(86, 0, 120, r.height()), "playrax", 24, INK, bold=800)
        search = Search(h, f"QLineEdit{{background:#191919;border:1px solid {LINE};border-radius:2px;color:{INK};padding:0 8px 0 32px;font-size:13px;min-height:32px;}}"
                           f"QLineEdit:focus{{border-color:{RED};}}", icon_at=10)
        search.textEdited.connect(lambda _t: h.show_home())
        entries = {name: (icon, words, run) for name, icon, words, run in h.entries()}
        have = lambda name, icon=None: [place(icon or entries[name][0], *entries[name][1:])] if name in entries else []        # noqa: E731
        go = lambda key: (lambda: self.show_place(key), lambda: self.place_ == key and h.looking_at in ("home", "game"))      # noqa: E731

        def last():
            games = [g for g in h.games() if h.last_played(g)]
            return max(games, key=h.last_played) if games else None

        def again(p, r, b):
            game = last()
            if game is None:
                return
            box_ = r.adjusted(18, 4, -18, -4)
            pix = self.wall.tiles.get(game, box_.width(), box_.height(), b.devicePixelRatioF(), logo=False)
            if pix is not None:
                p.drawPixmap(box_, pix, QRectF(pix.rect()))
            p.fillRect(box_, QColor(10, 14, 30, 150 if b.near else 185))
            write(p, QRectF(box_.left() + 6, box_.top() + 8, box_.width() - 12, 22), game.name, 14, INK, bold=600, align=MIDDLE)
            sign(p, "play", box_.center() + QPointF(1, 2), 26, INK, 2.2)
            write(p, QRectF(box_.left() + 6, box_.bottom() - 28, box_.width() - 12, 20), last_played(h, game), 12, INK, align=MIDDLE)
        continue_ = Press(again, lambda: last() is not None and h.play(last()), height=112)
        column(Painted(mark, height=84), row(16, (search, 1), 16), 14, *have("store", "globe"), place("heart", tr("gui_library_label"), *go("library")),
               place("grid", tr("gui_collections"), *go("collections")), place("palette", tr("themes_title"), lambda: h.open("theme_store")), *have("console"),
               *(place(icon, words, run, (lambda n=name: h.looking_at == n[5:]) if name.startswith("page:") else None)
                 for name, icon, words, run in h.extension_entries()), None, continue_, 10, *have("add"), *have("logs"), place("gear", tr("gui_settings"), entries["settings"][2]),
               14, parent=box)
        return box

    def show_place(self, key: str) -> None:
        self.place_ = key
        self.h.show_home()
        self.fill()

    def header(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: p.fillRect(r, QColor(BACK)), height=134)

        def title(p, r):
            write(p, r, tr("gui_collections") if self.place_ == "collections" else tr("gui_library_label") if self.place_ == "library" else {"+recent": tr("sort_recent"), "+favorites": tr("gui_favorites")}.get(self.place_, self.place_[1:]), 15, INK, bold=500)

        def address(p, r):
            panel(p, r, QColor(FIELD), 2)
            x = write(p, r.adjusted(12, 0, 0, 0), "playrax://", 13, FAINT)
            write(p, r.adjusted(12 + x, 0, 0, 0), self.place_.lstrip("+").lower().replace(" ", "-") + "/", 13, INK)
        self.address = Painted(address, height=32)
        self.title = Painted(title, height=26)

        def tool(icon, run, tip):
            return Press(lambda p, r, b: sign(p, icon, r.center(), 18, INK if b.near else SOFT, 2.2), run, width=34, height=32, tip=tip)

        def order(key, words):
            def paint(p, r, b):
                on = h.sort == key
                panel(p, r, QColor("#5a1f25" if on else "#2a1417" if b.near else "#1f1214"), 2, QColor("#7e2f36"))
                sign(p, "sort", QPointF(17, r.center().y()), 13, INK if on else SOFT, 2.2)
                write(p, r.adjusted(30, 0, 0, 0), words, 13, INK if on or b.near else SOFT, bold=600)
            return Press(paint, lambda: (h.set_sort(key), self.redraw()), width=round(breadth(words, 13, 600)) + 46, height=30)
        narrow = tool("filter", None, tr("gui_filter_panel_title"))
        narrow.clicked.connect(lambda _=False: h.filter_menu(narrow, sort=False))
        first = row(26, (self.title, 1))
        h.dock_notices(first)
        first.addSpacing(18)
        second = row(20, tool("chevron_left", h.show_home, tr("gui_library_label")), tool("chevron_right", lambda: h.open_game(h.selected()), tr("gui_details_word")),
                     tool("refresh", h.app.look_again, tr("library_refresh_button")), 8, (self.address, 1), 10,
                     narrow, 20)
        third = row(None, order("name", tr("sort_name")), order("recent", tr("sort_recent")), order("playtime", tr("sort_playtime")), None)
        column(8, first, 4, second, 14, third, None, parent=bar)
        return bar

    def fill(self, *_args) -> None:
        h, games = self.h, self.h.visible()
        strip = Look(width=196, ratio=0.794, gap=(14, 30), radius=1, row=True)
        if self.place_ == "collections":
            recent = [g for s in recently(h, games, strip) for g in s.games]
            liked = [g for g in games if h.is_favorite(g)]
            sections = [Section(tr("sort_recent"), recent, strip, note="+recent", heading=48), Section(tr("gui_favorites"), liked, strip, note="+favorites", heading=48),
                        *(Section(name, some, strip, note="+" + name, heading=48) for name, some in h.collections().items()),
                        Section(tr("gui_all_games"), games, strip, note="library", heading=48)]
        elif self.place_ == "+recent":
            sections = recently(h, games, Look(width=300, ratio=0.5, gap=(14, 14), radius=1, foot=34), heading=48)
        else:
            key = self.place_[1:]
            some = games if self.place_ == "library" else [g for g in games if h.is_favorite(g)] if key == "favorites" else h.collections().get(key, [])
            sections = shelves(h, some, Look(width=196, ratio=0.794, gap=(14, 14), radius=1, foot=34), heading=48, count=False)
        self.wall.show_sections(sections)
        self.title.update()
        self.redraw()

    def heading(self, p, r, section, n, wall) -> None:
        line = r.adjusted(0, 6, 0, -6)
        x = write(p, line, section.title, 20, INK, bold=300) + 14
        x += write(p, line.adjusted(x, 3, 0, 0), f"{len(section.games)} {tr('gui_games_word').lower()}", 13, FAINT, bold=600) + 18
        words = tr("gui_open_word") + "…"
        if self.place_ == "+recent" or section.fold or not section.look.row:
            return
        link = QRectF(r.right() - breadth(words, 14, 500) - 8, line.top(), breadth(words, 14, 500) + 8, line.height())
        write(p, link, words, 14, INK if link.contains(wall._pointer) else SOFT, bold=500)
        wall._hot.append((link, "all:" + section.note, None))
        back, on = wall.can_push(n)
        for name, live, left in (("chevron_left", back, link.left() - 66), ("chevron_right", on, link.left() - 36)):
            if live:
                sign(p, name, QPointF(left + 12, line.center().y()), 18, INK, 2.4)
                wall._hot.append((QRectF(left, line.top(), 26, line.height()), f"push:{n}:{-1 if name.endswith('left') else 1}", None))

    def card(self, c) -> None:
        p, box, foot = c.p, c.box, c.foot
        panel(p, box.adjusted(0.5, 0.5, -0.5, -0.5), QColor(0, 0, 0, 0), 1, QColor(RED) if c.chosen or c.near > 0.4 else QColor(255, 255, 255, 40))
        if foot.height():
            write(p, foot.adjusted(2, 4, -2, 0), c.game.name, 14, INK, bold=600)
        if c.near <= 0:
            return
        p.setOpacity(c.near)
        band = QRectF(box.left(), box.bottom() - 58, box.width(), 58)
        p.fillRect(band, QColor(15, 15, 15, 225))
        write(p, QRectF(band.left() + 10, band.top() + 4, band.width() - 20, 20), c.game.name, 13, INK, bold=600)
        go = QRectF(band.left() + 10, band.top() + 27, breadth(self.h.action_text(c.game), 12, 700) + 38, 23)
        panel(p, go, QColor("#ff7474" if c.over(go) else RED), 2)
        sign(p, "stop" if c.state == "stop" else "download" if c.state == "install" else "play", QPointF(go.left() + 13, go.center().y()), 12, INK, 2.8)
        write(p, go.adjusted(25, 0, 0, 0), self.h.action_text(c.game), 12, INK, bold=700)
        c.hot("play", go)
        p.setOpacity(1)

    def pressed(self, what: str, game) -> None:
        if what == "play":
            self.h.play(game)
        elif what.startswith("all:"):
            self.show_place(what[4:])
        elif what.startswith("push:"):
            _push, n, way = what.split(":")
            self.wall.push(int(n), int(way))
