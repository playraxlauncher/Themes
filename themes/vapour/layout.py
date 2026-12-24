"""Steam's window: the big words along the top, the list down the side, shelves in the middle and a bar along the foot."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QLinearGradient, QPainterPath
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (LEFT, MIDDLE, Canvas, Covers, Look, MenuLook, Painted, Press, Row, Search, Section, across, brand, breadth, column,
                                description, details, host, last_played, panel, played, recently, release_year, row, sign, size_on_disk, tr, write)

INK, SOFT, FAINT, BLUE = "#dcdedf", "#b8bcbf", "#8b929a", "#1a9fff"
MENU = MenuLook(back="#3d4450", line="#535c69", ink="#dcdedf", soft="#a3abb5", hover="#565f6d", accent="#ffffff", on_accent="#1a1f27", radius=3, round_rows=2, row=30, size=13, tick="box")
ORDER = {"name": "sort_name", "recent": "sort_recent", "playtime": "sort_playtime"}


def build(window, parent):
    return Vapour(host(window), parent)


class Vapour(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h = h
        h.menu_look = MENU
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(28, 18, 28, 30), back=self.wall_back)
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        h.set_home(self.wall)
        h.set_game_page(GamePage(h))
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
        first = row(12, Painted(lambda p, r: brand(p, QRectF(0, r.center().y() - 8, 16, 16), "#c5c9ce"), width=20, height=24), menu("Playrax", lambda: [*some("settings", "logs"), None, (tr("tray_quit"), h.app.request_quit)]),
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
               row(8, (search, 1), 6, self.narrow(small), 8), 6, row(8, (kinds, 1), 8), 4, (view, 1), parent=box)
        view.show()
        return box

    def narrow(self, small) -> Press:
        h = self.h
        button = small("sliders", lambda: h.filter_menu(button), tr("gui_filter_panel_title"))
        before = button._paint

        def paint(p, r, b):
            before(p, r, b)
            if h.filtering():
                panel(p, QRectF(r.right() - 9, 3, 6, 6), QColor(BLUE), 3)
        button._paint = paint
        return button

    def orders(self) -> list:
        return self.h.order_rows()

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
        recent = [g for s in recently(h, games, Look()) for g in s.games][:14]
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


class GamePage(QWidget):
    """The game's picture with its lettering on it, the bar with Play, a line of links, and what is known about it."""

    def __init__(self, h):
        super().__init__()
        self.h, self.sizes, self.high = h, {}, {}
        self.page = Canvas(h, self.paint, back=self.behind)
        column((self.page, 1), parent=self)

    def show_game(self, game) -> None:
        self.page.show_game(game)
        if game is not None and game.id not in self.sizes:
            self.sizes[game.id] = ""
            size_on_disk(self.h, game, lambda words, i=game.id: (self.sizes.__setitem__(i, words), self.page.viewport().update()), until=self)

    @staticmethod
    def behind(p, r) -> None:
        p.fillRect(r, QColor("#1b2028"))

    def paint(self, c) -> float:
        h, p, game = self.h, c.p, c.game
        if game is None:
            return 0
        tall = min(c.w * 0.323, max(300.0, c.h * 0.50))
        hero = QRectF(0, 0, c.w, tall)
        # The picture once more under the bar and on, dark: Steam colours the page with it.
        p.save()
        p.setOpacity(0.32)
        c.picture(QRectF(0, tall, c.w, tall), "hero", up=1.0)
        p.setOpacity(1)
        g = QLinearGradient(0, tall, 0, tall * 2)
        g.setColorAt(0, QColor(27, 32, 40, 120))
        g.setColorAt(0.8, QColor(27, 32, 40, 255))
        p.fillRect(QRectF(0, tall, c.w, tall + 1), g)
        p.restore()
        if not c.picture(hero, "hero"):
            p.fillRect(hero, across(hero, "#3d4450", "#23262e", down=True))
        g = QLinearGradient(hero.topLeft(), hero.bottomLeft())
        g.setColorAt(0.55, QColor(0, 0, 0, 0))
        g.setColorAt(1.0, QColor(0, 0, 0, 120))
        p.fillRect(hero, g)
        if not c.picture(QRectF(32, tall - 40 - tall * 0.42, c.w * 0.36, tall * 0.42), "logo", whole=True, align=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom):
            write(p, QRectF(32, tall - 84, c.w - 64, 56), game.name, 38, "#ffffff", bold=700)
        # The bar.
        bar = QRectF(0, tall, c.w, 88)
        p.fillRect(bar, QColor(14, 20, 27, 150))
        go = QRectF(24, tall + 20, 200, 48)
        busy = c.mode in ("stop", "progress", "install", "update", "ext_update", "gate")
        colours = ("#47bfff", "#1a44c2") if busy else ("#70d61d", "#01a75b")
        if c.over(go):
            colours = ("#8ad6ff", "#2f63ff") if busy else ("#8cf02f", "#02c76c")
        if c.mode in ("busy", "stopping", "disabled"):
            colours = ("#535c69", "#3d4450")
        g = QLinearGradient(go.topLeft(), go.topRight())
        g.setColorAt(0, QColor(colours[0]))
        g.setColorAt(0.6, QColor(colours[1]))
        panel(p, go, g if c.share < 0 else QColor("#3d4450"), 2)
        if 0 <= c.share:
            panel(p, QRectF(go.left(), go.top(), go.width() * c.share, 48), g, 2)
        words = c.words.upper()
        x = go.center().x() - (breadth(words, 17, 600, spacing=0.6) + 30) / 2
        sign(p, {"stop": "close", "install": "download", "progress": "download", "update": "download", "ext_update": "refresh"}.get(c.mode, "play"), QPointF(x + 9, go.center().y()), 19, "#ffffff", 3.0)
        write(p, QRectF(x + 30, go.top(), go.right() - x - 34, 48), words, 17, "#ffffff", bold=600, spacing=0.6)
        c.hot(go, c.play, h.status_text(game))
        x = go.right() + 30
        for icon, title, value in (("clock", tr("gui_last_played"), last_played(h, game)), ("logs", tr("gui_playtime"), played(game)), ("disk", tr("gui_size_on_disk"), self.sizes.get(game.id) or "–")):
            wide = max(breadth(title.upper(), 11, 600, spacing=0.7), breadth(value, 14)) + 62
            if x + wide > c.w - 160:
                break
            sign(p, icon, QPointF(x + 13, tall + 44), 23, SOFT, 1.7)
            write(p, QRectF(x + 36, tall + 25, wide, 18), title.upper(), 11, "#dcdedf", bold=600, spacing=0.7)
            write(p, QRectF(x + 36, tall + 43, wide, 22), value, 14, FAINT)
            x += wide
        x, loved = c.w - 24 - 3 * 42 + 6, h.is_favorite(game)
        for icon, run, tip in (("gear", lambda: h.game_menu(game, QCursor.pos(), include_play=False), tr("gui_more_word")), ("info", lambda: h.show_details(""), tr("gui_all_details")),
                               ("star_filled" if loved else "star", lambda: (h.favorite(game), c.viewport().update()), tr("menu_unfavorite" if loved else "menu_favorite"))):
            b = QRectF(x, tall + 26, 36, 36)
            panel(p, b, QColor("#67707b" if c.over(b) else "#3d4450"), 2)
            sign(p, icon, b.center(), 18, "#f5c518" if icon == "star_filled" else "#ffffff")
            c.hot(b, run, tip)
            x += 42
        # The links.
        y = tall + 88
        p.fillRect(QRectF(0, y, c.w, 44), QColor(255, 255, 255, 12))
        x = 24.0
        links = [(tr("gui_properties"), lambda: h.open("properties", game)), (tr("gui_edit_metadata"), lambda: h.open("description", game)), (tr("gui_edit_artwork"), lambda: h.open("artwork", game)),
                 *((name, lambda name=name: h.show_details(name)) for name in h.tabs())]
        if game.is_steam:
            links.insert(0, (tr("menu_steam_store"), lambda: h.window.open_url(f"https://store.steampowered.com/app/{game.appid}")))
        for words, run in links:
            b = QRectF(x - 10, y + 7, breadth(words, 13.5, 500) + 20, 30)
            if b.right() > c.w - 16:
                break
            if c.over(b):
                panel(p, b, QColor("#3d4450"), 2)
            write(p, b, words, 13.5, "#ffffff" if c.over(b) else SOFT, bold=500, align=MIDDLE)
            c.hot(b, run)
            x = b.right() + 16
        # And two columns.
        y += 68
        two = c.w > 760
        side = min(390.0, c.w * 0.32) if two else c.w - 48
        text = c.w - 48 - side - 28 if two else c.w - 48

        def caption(x, y, wide, words):
            at = x + write(p, QRectF(x, y, wide, 24), words.upper(), 13, SOFT, bold=600, spacing=1.0) + 12
            p.fillRect(QRectF(at, y + 12, max(0.0, x + wide - at), 1), QColor(255, 255, 255, 26))
        caption(24, y, text, tr("gui_about_this_game"))
        box = QRectF(24, y + 34, text, 0)
        words = None if description(game) else tr("gui_no_data")
        high = self.high.get(game.id, 60.0)              # as tall as it was the last time it was painted
        panel(p, QRectF(box.left(), box.top(), text, high + 36), QColor(255, 255, 255, 14), 3)
        now = c.prose(QRectF(44, y + 52, text - 40, 0), 14.5, INK, link="#66c0f4", heading="#ffffff", spacing=1.6, words=words)
        if now != high:
            self.high = {game.id: now}
            high = now
            c.viewport().update()
        foot = box.top() + high + 60
        x, y = (24 + text + 28, y) if two else (24, foot)
        caption(x, y, side, tr("gui_details_word"))
        known = details(game)
        rows = [(tr("gui_platform_label"), "Windows" if game.platform == "windows" else "Linux"), (tr("gui_library_label"), "Steam" if game.is_steam else "Playrax"),
                *((tr(k), ", ".join(known.get(n, []))) for n, k in (("developers", "gui_developer"), ("publishers", "gui_publisher"), ("genres", "gui_genres"),
                                                                   ("game_modes", "gui_game_modes"), ("player_perspectives", "gui_perspectives"), ("themes", "gui_themes"))), (tr("gui_released"), release_year(game))]
        top, at = y + 34, y + 48
        lines = [(title, value) for title, value in rows if value]
        need = sum(c.para(QRectF(x + 136, at, side - 156, 0), value, 13, "#00000000") + 9 for _title, value in lines)
        panel(p, QRectF(x, top, side, need + 24), QColor(255, 255, 255, 14), 3)
        for title, value in lines:
            write(p, QRectF(x + 16, at, 118, 19), title, 13, FAINT)
            at += c.para(QRectF(x + 136, at, side - 156, 0), value, 13, INK) + 9
        return max(foot, at + 20) + 20
