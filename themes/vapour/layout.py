"""Steam's window: the big words along the top, the list down the side, the shelves with what is new over them, and a page for a game.

Every size and colour here was measured on Steam itself, in December 2026.
"""

import getpass
import time

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QLinearGradient, QPainterPath, QPen, QPixmap, QPolygonF, QTransform
from PySide6.QtWidgets import QWidget

from playrax.api.layout import (MIDDLE, RIGHT, Canvas, Covers, Look, MenuLook, Painted, Press, Search, Section, across, brand, breadth, column, description, details, host,
                                last_played, mark, news, panel, played, recently, release_year, row, save_state, sign, size_on_disk, tr, write)

INK, SOFT, FAINT, DIM, BLUE = "#dcdedf", "#b8bcbf", "#8b929a", "#6b7078", "#1a9fff"
HEAD, SIDE, PAGE, TOP = "#171d25", "#24282f", "#24282f", "#2d333c"
MENU = MenuLook(back="#3d4450", line="#535c69", ink="#dcdedf", soft="#a3abb5", hover="#565f6d", accent="#ffffff", on_accent="#1a1f27", radius=3, round_rows=2, row=30, size=13, tick="box")
ORDER = {"name": "sort_name", "recent": "sort_recent", "playtime": "sort_playtime"}


def build(window, parent):
    return Vapour(host(window), parent)


# ── Steam's signs are filled, and Playrax's are lines ────────────────────────
def squares(p, m, size, ink):
    each = size * 0.42
    for x in (-1, 1):
        for y in (-1, 1):
            p.fillRect(QRectF(m.x() + x * size * 0.29 - each / 2, m.y() + y * size * 0.29 - each / 2, each, each), QColor(ink))


def cog(p, m, size, ink, hole):
    p.save()
    p.translate(m)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(ink))
    for _ in range(4):
        p.drawRoundedRect(QRectF(-size * 0.13, -size * 0.5, size * 0.26, size), size * 0.05, size * 0.05)
        p.rotate(45)
    p.drawEllipse(QPointF(0, 0), size * 0.36, size * 0.36)
    p.setBrush(QColor(hole))
    p.drawEllipse(QPointF(0, 0), size * 0.15, size * 0.15)
    p.restore()


def heart(p, m, size, ink):
    s = size / 2
    path = QPainterPath(QPointF(m.x(), m.y() + s * 0.85))
    path.cubicTo(m.x() - s * 1.7, m.y() - s * 0.25, m.x() - s * 0.75, m.y() - s * 1.35, m.x(), m.y() - s * 0.45)
    path.cubicTo(m.x() + s * 0.75, m.y() - s * 1.35, m.x() + s * 1.7, m.y() - s * 0.25, m.x(), m.y() + s * 0.85)
    p.fillPath(path, QColor(ink))


def told(p, m, size, ink, hole):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(ink))
    p.drawEllipse(m, size / 2, size / 2)
    p.setBrush(QColor(hole))
    p.drawEllipse(QPointF(m.x(), m.y() - size * 0.23), size * 0.075, size * 0.075)
    p.drawRect(QRectF(m.x() - size * 0.065, m.y() - size * 0.08, size * 0.13, size * 0.36))


def dial(p, m, size, ink, hole):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(ink))
    p.drawEllipse(m, size / 2, size / 2)
    p.setPen(QPen(QColor(hole), size * 0.10, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(m, QPointF(m.x(), m.y() - size * 0.28))
    p.drawLine(m, QPointF(m.x() + size * 0.18, m.y() + size * 0.12))


def triangle(p, m, size, ink):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(ink))
    p.drawPolygon(QPolygonF([QPointF(m.x() - size * 0.38, m.y() - size * 0.5), QPointF(m.x() + size * 0.5, m.y()), QPointF(m.x() - size * 0.38, m.y() + size * 0.5)]))


def tux(p, m, size, ink, hole):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(ink))
    p.drawEllipse(QPointF(m.x(), m.y() - size * 0.24), size * 0.22, size * 0.25)
    p.drawEllipse(QPointF(m.x(), m.y() + size * 0.14), size * 0.36, size * 0.36)
    p.setBrush(QColor(hole))
    p.drawEllipse(QPointF(m.x(), m.y() + size * 0.18), size * 0.19, size * 0.26)


def arrow(p, m, size, ink, way):
    p.setPen(QPen(QColor(ink), size * 0.17, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap, Qt.PenJoinStyle.MiterJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)
    tip = QPointF(m.x() + way * size * 0.45, m.y())
    p.drawLine(QPointF(m.x() - way * size * 0.5, m.y()), tip)
    p.drawPolyline([QPointF(tip.x() - way * size * 0.42, tip.y() - size * 0.42), tip, QPointF(tip.x() - way * size * 0.42, tip.y() + size * 0.42)])


def ago(when: float) -> str:
    """The day something was written, as short as it can be."""
    days = int((time.time() - when) // 86400)
    return tr("recent_today") if days <= 0 else tr("time_yesterday") if days == 1 else time.strftime("%x", time.localtime(when))


def frosted(p, box, pix, part, dark=0.45):
    """A strip of a picture, out of focus."""
    if pix is not None and not pix.isNull():
        cut = pix.copy(part.toRect()).scaled(20, 5, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        p.drawPixmap(box, cut.scaled(160, 40, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation), QRectF(0, 0, 160, 40))
    p.fillRect(box, QColor(20, 24, 30, round(255 * dark)))


class Vapour(QWidget):
    def __init__(self, h, parent):
        super().__init__(parent)
        self.h = h
        h.menu_look = MENU
        self.told, self.first, self.files, self.asked = [], 0, {}, ""
        self.wall = Covers(h, card=self.card, heading=self.heading, margins=(24, 0, 24, 40), back=lambda p, r: p.fillRect(r, QColor(PAGE)))
        self.wall.opened.connect(h.open_game)
        self.wall.started.connect(h.play)
        self.wall.asked.connect(h.game_menu)
        self.wall.pressed.connect(self.pressed)
        h.set_home(self.wall)
        h.set_game_page(GamePage(h))
        self.list = Games(h)
        h.park(h.library_view)
        self.left = self.side()
        # Steam has its downloads at the foot. Without that bar they are where Playrax has them.
        foot = [self.foot()] if h.option("foot", True) else []
        h.shows_work(bool(foot))
        column(self.top(), (row((self.left, 0), (h.page_area, 1)), 1), *foot, parent=self)
        h.on_games(self.fill, until=self)
        h.on("page_changed", lambda _key: self.update_all(), until=self)
        h.on("game_stopped", lambda *_: self.fill(), until=self)
        h.app.notices.changed.connect(self.update_all)
        self.fill()

    def update_all(self) -> None:
        self.waiting.setVisible(bool(self.h.app.notices.extension_updates()))
        self.left.setVisible(not self.h.at_place)                # the list of games is the library's, and a shop has all of the window
        for child in self.findChildren(Press):
            child.update()

    # ── along the top ──
    def top(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, box: p.fillRect(box, QColor(HEAD)), height=78)

        def menu(words, rows):
            button = Press(lambda p, box, b: write(p, box, words, 12, "#ffffff" if b.near else FAINT, align=MIDDLE), None, width=round(breadth(words, 12)) + 15, height=24)
            button.clicked.connect(lambda _=False: h.menu(button, rows()))
            return button
        entries = {name: (words, run) for name, _icon, words, run in h.entries()}
        some = lambda *names: [entries[n] for n in names if n in entries]        # noqa: E731
        whole = lambda: [*some("settings", "logs"), None, (tr("tray_quit"), h.app.request_quit)]        # noqa: E731

        def bell(p, box, b):
            new = h.app.notices.unseen()
            panel(p, box, QColor("#7aa516" if b.near else "#5c7e10") if new else QColor("#3d4450" if b.near else "#262d36"), 2)
            sign(p, "bell", box.center(), 15, "#ffffff" if new or b.near else SOFT, 2.6)

        def updates(p, box, b):
            panel(p, box, QColor("#4bb4ff" if b.near else BLUE), 2)
            sign(p, "download", box.center(), 15, "#ffffff", 2.4)
        waiting = Press(updates, lambda: h.open("store", show="updates"), width=48, height=24, tip=tr("gui_updates_word"))
        waiting.setVisible(bool(h.app.notices.extension_updates()))
        self.waiting = waiting                                   # see update_all: what listens for itself goes on when this window has gone
        name = h.option("name", "") or getpass.getuser()
        face = QPixmap(h.option("picture", ""))

        def account(p, box, b):
            panel(p, box, QColor("#3d4450" if b.near else "#262d36"), 2)
            panel(p, QRectF(0, 0, 24, 24), QColor("#2f3641"), 2)
            if face.isNull():
                brand(p, QRectF(4, 4, 16, 16), "#c5c9ce")
            else:                                                # the middle of it, as a square
                side = min(face.width(), face.height())
                p.drawPixmap(QRectF(0, 0, 24, 24), face, QRectF((face.width() - side) / 2, (face.height() - side) / 2, side, side))
            p.fillRect(QRectF(24, 0, 2, 24), QColor("#57cbde"))
            write(p, box.adjusted(32, 0, 0, 0), name, 12, "#57b2f0")
            sign(p, "chevron_down", QPointF(box.right() - 13, box.center().y() + 1), 10, "#57b2f0", 2.6)
        who = Press(account, None, width=round(breadth(name, 12)) + 58, height=24, tip=tr("gui_settings"))
        who.clicked.connect(lambda _=False: h.menu(who, whole()))
        right = row(8, waiting)
        h.dock_notices(right, bell, width=48, height=24)
        right.addWidget(who)
        who.setVisible(bool(h.option("account", True)))
        if "console" in entries:
            def screen(p, box, b):
                ink = QColor("#ffffff" if b.near else FAINT)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(ink, 1.6))
                p.drawRect(QRectF(box.center().x() - 7, box.center().y() - 6, 14, 9))
                p.fillRect(QRectF(box.center().x() - 4, box.center().y() + 5, 8, 1.8), ink)
            right.addWidget(Press(screen, entries["console"][1], width=32, height=24, tip=entries["console"][0]))
        first = row(0, 13, Painted(lambda p, r: brand(p, QRectF(0, r.center().y() - 8, 16, 16), "#c5c9ce"), width=18, height=24), menu("Playrax", whole),
                    menu(tr("menu_view"), lambda: [(tr("gui_library_label"), h.show_home), *some("console"), (tr("library_refresh_button"), h.app.look_again)]),
                    menu(tr("gui_games_word"), lambda: some("add", "store")),
                    menu(tr("settings_extensions"), lambda: [(w, r) for _n, _i, w, r in h.extension_entries()] or some("store")), None, right, 12)

        def word(words, run, on):
            def paint(p, box, b):
                write(p, box.adjusted(0, 0, 0, -8), words, 18, BLUE if b.on else "#ffffff" if b.near else INK, bold=600, align=MIDDLE)
                if b.on:
                    p.fillRect(QRectF(box.left() + 10, 29, box.width() - 20, 3), QColor(BLUE))
            return Press(paint, run, width=round(breadth(words, 18, 600)) + 21, height=38, on=on)

        def way(to, run, live):
            return Press(lambda p, box, b: arrow(p, QPointF(box.center().x(), 14), 16, FAINT if live() else "#434953", to), run, width=32, height=38)
        words = [way(-1, lambda: h.go_back() if h.at_place else h.show_home(), lambda: not h.at_home), way(1, lambda: h.at_home and h.open_game(h.selected()), lambda: h.at_home)]
        if "store" in entries:
            words.append(word(tr("gui_store_word").upper(), entries["store"][1], lambda: h.looking_at == "store"))
        words.append(word(tr("gui_library_label").upper(), h.show_home, lambda: h.looking_at in ("home", "game")))
        words.append(word(tr("gui_settings").upper(), entries["settings"][1], lambda: h.looking_at == "settings"))
        column(5, first, 0, row(0, 7, *words, None), 11, parent=bar)
        return bar

    # ── down the side ──
    def side(self) -> QWidget:
        h = self.h
        box = Painted(lambda p, r: (p.fillRect(r, QColor(SIDE)), p.fillRect(QRectF(r.right() - 2, 0, 2, r.height()), QColor("#17191b"))), width=275)

        def home(p, r, b):
            back = "#43464d" if h.at_home else "#34373e" if b.near else "#282b31"
            panel(p, r, QColor(back), 2)
            p.save()                                             # the mark that is hinted at on its right
            p.setClipRect(r)
            p.setOpacity(0.10)
            brand(p, QRectF(r.right() - 92, r.top() - 26, 84, 84), "#ffffff")
            p.restore()
            write(p, r.adjusted(7, 0, 0, 0), tr("gui_home_word"), 13, "#ffffff" if h.at_home or b.near else INK)

        def tiles(p, r, b):
            panel(p, r, QColor("#3a3d44" if b.near else "#282b31"), 2)
            squares(p, r.center(), 23, "#8b8d91" if b.near else "#55575b")

        def kinds(p, r, b):
            panel(p, r, QColor("#30333a" if b.near else "#1f2329"), 2)
            write(p, r.adjusted(8, 0, -24, 0), tr("gui_all_games") if not h.filtering() else tr("gui_filter_panel_title"), 13, "#aeb1b5" if not b.near else "#ffffff")
            sign(p, "chevron_down", QPointF(r.right() - 14, r.center().y()), 14, "#aeb1b5", 2.0)
        chooser = Press(kinds, None, width=188, height=32)
        chooser.clicked.connect(lambda _=False: h.filter_menu(chooser))

        def quick(paint, run, on, tip):
            return Press(lambda p, r, b: paint(p, r.center(), 15, BLUE if on() else "#ffffff" if b.near else "#7c8087", SIDE), lambda: (run(), self.update_all()), width=23, height=32, tip=tip)
        ready, windows = tr("gui_installed_word"), (tr("filter_steam_windows"), tr("filter_playrax_windows"))

        def rows():
            return {r.words: r for _title, some in h.filters() for r in some}

        def only_linux():
            found = rows()
            linux = any(found[w].ticked for w in windows if w in found)
            for w in windows:
                if w in found and found[w].ticked == linux:
                    found[w].run()

        def go(p, m, size, ink, _hole):
            p.setPen(QPen(QColor(ink), 1.6))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(m, size / 2 - 0.8, size / 2 - 0.8)
            triangle(p, QPointF(m.x(), m.y()), size * 0.46, ink)
        three = (quick(tux, only_linux, lambda: all(not rows()[w].ticked for w in windows if w in rows()), tr("filter_steam_linux")),
                 quick(dial, lambda: h.set_sort("name" if h.sort == "recent" else "recent"), lambda: h.sort == "recent", tr("sort_recent")),
                 quick(go, lambda: rows()[ready].run(), lambda: ready in rows() and rows()[ready].ticked, ready))
        search = Search(h, "QLineEdit{background:#1f2329;border:none;border-radius:2px;color:#dcdedf;padding:0 34px 0 34px;font-size:13px;min-height:32px;}", icon_at=8, icon_size=16, words=" ")

        def lines(p, r, b):
            ink = QColor(BLUE if h.filtering() else "#ffffff" if b.near else "#9a9da2")
            for i, wide in enumerate((18, 12, 6)):
                p.fillRect(QRectF(r.center().x() - 9 + (18 - wide) / 2, r.center().y() - 6 + i * 5, wide, 1.8), ink)
        more = Press(lines, None, parent=search, width=30, height=32, tip=tr("gui_filter_panel_title"))
        more.clicked.connect(lambda _=False: h.filter_menu(more))
        more.setGeometry(228, 0, 30, 32)
        column(0, 4, row(0, 7, (Press(home, h.show_home, height=32), 1), 4, Press(tiles, h.show_home, width=32, height=32, tip=tr("gui_library_label")), 8), 14,
               row(0, 7, chooser, 6, *three, None), 6, row(0, 7, (search, 1), 8), 9, (self.list, 1), parent=box)
        self.list.setParent(box)
        return box

    # ── along the foot ──
    def foot(self) -> QWidget:
        h = self.h
        bar = Painted(lambda p, r: (p.fillRect(r, QColor(HEAD)), p.fillRect(QRectF(0, 0, r.width(), 1), QColor("#2f3641"))), height=50)
        entries = {name: (words, run) for name, _icon, words, run in h.entries()}

        def tile(p, m, icon, ink):
            panel(p, QRectF(m.x() - 8, m.y() - 8, 16, 16), QColor(ink), 1)
            sign(p, icon, m, 13, HEAD, 3.0)

        def link(icon, words, run, last=False):
            wide = round(breadth(words, 13)) + 40

            def paint(p, r, b):
                ink = "#ffffff" if b.near else FAINT
                tile(p, QPointF(r.right() - 10 if last else 10, r.center().y()), icon, ink)
                write(p, r.adjusted(0, 0, -26, 0) if last else r.adjusted(26, 0, 0, 0), words, 13, ink, **({"align": RIGHT} if last else {}))
            return Press(paint, run, width=wide, height=40)

        def work(p, r, b):
            """What Steam says there, and a press on it opens what can be paused and stopped."""
            busy = h.app.notices.work()
            one = busy[0] if busy else None
            much = "" if one is None else tr("work_paused") if one.paused else "  ·  ".join(filter(None, (f"{one.percent}%" if one.total > 0 else "", one.pace)))
            words = f"{tr('gui_downloads_word')} - " + (f"{one.title}   {much}" if one is not None else tr("notices_none_running"))
            wide = min(r.width(), breadth(words, 13) + 27)
            x = r.center().x() - wide / 2
            ink = BLUE if busy else "#ffffff" if b.near else FAINT
            tile(p, QPointF(x + 8, r.center().y()), "download", ink)
            write(p, QRectF(x + 27, 0, wide - 27, r.height()), words, 13, "#ffffff" if b.near else INK if busy else FAINT)
            if busy:
                p.fillRect(QRectF(x, r.height() - 9, wide, 2), QColor("#3d4450"))
                p.fillRect(QRectF(x, r.height() - 9, wide * max(0.0, busy[0].fraction), 2), QColor(BLUE))
        middle = Press(work, h.open_work, height=48)
        h.app.notices.changed.connect(middle.update)
        left = link("plus", tr("gui_add_game"), entries["add"][1]) if "add" in entries else Painted(lambda *_: None, width=10)
        last = link("terminal", tr("gui_logs"), entries["logs"][1], True) if "logs" in entries else Painted(lambda *_: None, width=10)
        row(0, 15, left, (middle, 1), last, 15, parent=bar)
        return bar

    # ── the shelves ──
    def fill(self, *_args) -> None:
        h = self.h
        games = h.visible()
        shelves = [Section("news", [], heading=325, alone=True)] if self.told else []
        shelves.append(Section("add", [], heading=36, alone=True))
        recent = [g for s in recently(h, games, Look()) for g in s.games][:14]
        shelf = dict(width=175, ratio=1.503, gap=(16, 34), radius=0, row=True, grow=0.03, marks="")
        if recent and h.option("recent", True):
            shelves.append(Section(tr("gui_recent_games"), recent, Look(first=1.403, **shelf), heading=46))
        for name, some in h.collections().items():
            shelves.append(Section(name, some, Look(**shelf), note=str(len(some)), heading=46))
        shelves.append(Section(tr("gui_all_games"), games, Look(width=220, ratio=1.5, gap=(40, 40), radius=0, grow=0.03, marks=""), note=str(len(games)), heading=50))
        self.wall.show_sections(shelves)
        self.list.fill()
        lately = [g for g in recent if g.is_steam][:10]
        key = ",".join(g.id for g in lately)
        if key and key != self.asked and h.option("news", True):
            self.asked = key
            news(h, lately, self.heard, until=self)

    def heard(self, some) -> None:
        self.told, self.first = some, 0
        self.fill()

    def file(self, path: str) -> QPixmap:
        if path not in self.files:
            self.files[path] = QPixmap(path)
        return self.files[path]

    def whats_new(self, p, r, wall) -> None:
        whole = QRectF(0, r.top(), r.right() + 24, r.height())
        p.fillRect(whole, across(whole, TOP, TOP, "#20262e", HEAD, down=True))
        write(p, QRectF(r.left(), r.top() + 14, 400, 28), tr("gui_whats_new"), 16.5, "#dddddd", spacing=0.3)
        fit = max(1, int((r.width() + 16) // 328))
        for icon, live, x in (("chevron_left", self.first > 0, r.right() - 44), ("chevron_right", self.first + fit < len(self.told), r.right() - 8)):
            sign(p, icon, QPointF(x, r.top() + 28), 24, "#ffffff" if live else "#4b525d", 1.8)
            if live:
                wall.hot(f"news:{-1 if icon.endswith('left') else 1}", QRectF(x - 16, r.top() + 12, 32, 32))
        for i, one in enumerate(self.told[self.first:self.first + fit + 1]):
            x = r.left() + i * 328
            box = QRectF(x, r.top() + 61, 312, 176)
            whole_ = QRectF(x, box.top(), 312, 250)
            near = wall.over(whole_) and i < fit
            write(p, QRectF(x, r.top() + 40, 300, 20), ago(one.when), 12, DIM, spacing=0.4)
            pix = self.file(one.picture or self.h.picture_path(one.game, "hero"))
            path = QPainterPath()
            path.addRoundedRect(box, 5, 5)
            p.save()
            p.setClipPath(path, Qt.ClipOperation.IntersectClip)
            if pix.isNull():
                p.fillRect(box, across(box, "#3d4450", "#23262e", down=True))
            else:
                share = min(pix.width() / box.width(), pix.height() / box.height())
                part = QRectF(0, 0, box.width() * share, box.height() * share)
                part.moveCenter(QRectF(pix.rect()).center())
                p.drawPixmap(box, pix, part)
            if near:
                p.fillRect(box, QColor(255, 255, 255, 22))
            p.restore()
            y, words = box.bottom() + 3, one.title
            for n in range(2):                                   # over two lines at the most
                if breadth(words, 14.5, spacing=0.4) <= 308 or n == 1:
                    write(p, QRectF(x, y, 308, 18), words, 14.5, "#ffffff" if near else SOFT, spacing=0.4)
                    y += 18
                    break
                cut = len(words)
                while cut > 1 and breadth(words[:cut], 14.5, spacing=0.4) > 308:
                    cut = words.rfind(" ", 0, cut)
                cut = cut if cut > 1 else 30
                write(p, QRectF(x, y, 330, 18), words[:cut], 14.5, "#ffffff" if near else SOFT, spacing=0.4)
                words, y = words[cut:].strip(), y + 18
            wide = min(300, breadth(one.game.name, 13) + 34)
            panel(p, QRectF(x, y + 4, wide, 20), QColor(255, 255, 255, 14), 2)
            icon = self.file(self.h.picture_path(one.game, "icon"))
            if not icon.isNull():
                p.drawPixmap(QRectF(x, y + 4, 20, 20), icon, QRectF(icon.rect()))
            write(p, QRectF(x + 26, y + 4, wide - 30, 20), one.game.name, 13, DIM)
            if i < fit:
                wall.hot(f"read:{self.first + i}", whole_)

    def heading(self, p, r, section, n, wall) -> None:
        if section.title == "news":
            self.whats_new(p, r, wall)
            return
        if section.title == "add":
            whole = QRectF(0, r.top(), r.right() + 24, 200)
            p.fillRect(whole, across(whole, TOP, PAGE, down=True))
            words = tr("gui_add_shelf")
            wide = breadth(words, 14) + 31
            zone = QRectF(r.center().x() - wide / 2, r.top() + 8, wide, 28)
            ink = "#ffffff" if wall.over(zone) else DIM
            p.setPen(QPen(QColor(ink), 1.2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(zone.left() + 8, zone.center().y()), 7.5, 7.5)
            sign(p, "plus", QPointF(zone.left() + 8, zone.center().y()), 11, ink, 2.0)
            write(p, zone.adjusted(25, 0, 0, 0), words, 14, ink)
            wall.hot("shelf", zone)
            return
        line = QRectF(r.left(), r.top() + 5, r.width(), 28)
        x = r.left() + write(p, line, section.title, 16, INK, spacing=0.4) + 7
        if section.note:
            x += write(p, line.adjusted(x - r.left(), 0, 0, 0), f"({section.note})", 14.5, FAINT) + 7
        y = line.center().y()
        if section.look.row:
            back, on = wall.can_push(n)
            for name, live, x2 in (("chevron_left", back, r.right() - 44), ("chevron_right", on, r.right() - 8)):
                sign(p, name, QPointF(x2, y), 22, "#ffffff" if live else "#5a616c", 1.8)
                if live:
                    wall.hot(f"push:{n}:{-1 if name.endswith('left') else 1}", QRectF(x2 - 16, y - 16, 32, 32))
            p.fillRect(QRectF(x + 6, y, max(0, r.right() - 72 - x), 1), QColor(255, 255, 255, 24))
            return
        x += 14
        x += write(p, line.adjusted(x - r.left(), 1, 0, 0), tr("sort_title").upper(), 13, "#9c9d99", spacing=1.6) + 9
        words = tr(ORDER.get(self.h.sort, "sort_name"))
        chip = QRectF(x, y - 11, breadth(words, 12) + 32, 21)
        panel(p, chip, QColor("#4b4f56" if wall.over(chip) else "#3a3e44"), 2)
        write(p, chip.adjusted(7, 0, 0, 0), words, 12, INK)
        sign(p, "chevron_down", QPointF(chip.right() - 12, y), 11, SOFT, 2.2)
        wall.hot("sort", chip)
        p.fillRect(QRectF(chip.right() + 8, y, max(0, r.right() - chip.right() - 8), 1), QColor(255, 255, 255, 24))

    def card(self, c) -> None:
        p, box = c.p, c.box
        if c.near > 0:
            light = QLinearGradient(box.topLeft(), box.bottomRight())
            light.setColorAt(0, QColor(255, 255, 255, round(56 * c.near)))
            light.setColorAt(0.55, QColor(255, 255, 255, 0))
            p.fillRect(box, light)
        if c.state == "install" and not c.first:                                 # not here yet: a little darker, with the arrow in its corner
            p.fillRect(box, QColor(20, 24, 30, 70))
            sign(p, "download", QPointF(box.left() + 24, box.bottom() - 24), 26, QColor(255, 255, 255, 120), 2.0)
        elif c.standing in ("update", "missing") and not c.first:                # and in the same corner what else there is to say
            mark(p, QPointF(box.left() + 24, box.bottom() - 24), c.standing, 30, BLUE)
        if not c.first:
            return
        # The one played last: how long, and the square button to go on with it.
        strip = QRectF(box.left(), box.bottom() - box.height() * 0.345, box.width(), box.height() * 0.345)
        look = c.wall.sections[next(i for i, s in enumerate(c.wall.sections) if s.look.first)].look
        pix = c.wall._picture(box, look, c.game)
        above = QRectF(box.left(), box.top(), box.width(), box.height() - strip.height())
        shown = c.wall.tiles.get(c.game, above.width(), above.height(), c.wall.devicePixelRatioF(), logo=True, radius=0)
        if shown is not None and not shown.isNull():             # its lettering in the middle of what can be seen of it
            p.drawPixmap(above, shown, QRectF(shown.rect()))
        if pix is not None and not pix.isNull():
            frosted(p, strip, pix, QRectF(0, pix.height() * 0.50, pix.width(), pix.height() * 0.3))
        else:
            p.fillRect(strip, QColor(36, 42, 52, 226))
        side = min(60.0, strip.height() - 24)
        zone = QRectF(strip.left() + 8, strip.top() + 14, side, side)
        running, lit, away = c.state == "stop", c.over(zone), c.state == "install"
        g = QLinearGradient(zone.topLeft(), zone.topRight())
        g.setColorAt(0, QColor("#4a8df5" if running or away else "#2bd06f" if lit else "#0eac54"))
        g.setColorAt(1, QColor("#2a62c8" if running or away else "#55dd4c" if lit else "#35bf40"))
        panel(p, zone, g, 2)
        if running or away:
            sign(p, "close" if running else "download", zone.center(), 26, "#ffffff", 2.4)
        else:
            triangle(p, zone.center() + QPointF(2, 0), 24, "#d9f5e1")
        c.hot("play", zone)
        x = zone.right() + 16
        write(p, QRectF(x, strip.top() + 10, strip.right() - x - 6, 18), tr("gui_playtime").upper(), 12, INK, spacing=1.2)
        write(p, QRectF(x, strip.top() + 29, strip.right() - x - 6, 18), played(c.game), 12.5, SOFT)
        write(p, QRectF(x, strip.top() + 47, strip.right() - x - 6, 18), f"{tr('gui_last_played')}: {last_played(self.h, c.game)}", 12.5, SOFT)

    def pressed(self, what: str, game) -> None:
        if what == "play":
            self.h.play(game)
        elif what == "sort":
            self.h.menu_at(QCursor.pos(), self.h.order_rows())
        elif what == "shelf":
            self.h.open("new_collection")
        elif what.startswith("push:"):
            _push, n, way = what.split(":")
            self.wall.push(int(n), int(way))
        elif what.startswith("news:"):
            self.first = max(0, min(len(self.told) - 1, self.first + 3 * int(what[5:])))
            self.wall.viewport().update()
        elif what.startswith("read:"):
            self.h.window.open_url(self.told[int(what[5:])].url)


class Games(Canvas):
    """The list down the side: favourites, collections and the rest, each under a name that folds it away."""

    TALL = 26

    def __init__(self, h):
        super().__init__(h, self.paint, back=lambda p, r: p.fillRect(r, QColor(SIDE)))
        self.groups: list[tuple[str, list]] = []
        self.shut: set[str] = set()
        self.at: list[tuple[float, object]] = []
        self.states: dict[str, tuple[str, str]] = {}
        h.watch(self.changed, until=self)
        for event in ("game_selected", "page_changed"):
            h.on(event, lambda *_: self.seen(), until=self)

    def changed(self, game_id: str) -> None:
        self.states.pop(game_id, None)
        self.viewport().update()

    def fill(self) -> None:
        h, games = self.host, self.host.visible()
        self.states.clear()
        groups, placed = [], set()
        loved = [g for g in games if h.is_favorite(g)]
        for name, some in ((tr("gui_favorites"), loved), *h.collections().items()):
            if some:
                groups.append((name, some))
                placed |= {g.id for g in some}
        rest = [g for g in games if g.id not in placed]
        for name, some in ((tr("gui_installed_word"), [g for g in rest if self.state(g)[0] != "install"]), (tr("gui_not_installed_word"), [g for g in rest if self.state(g)[0] == "install"])):
            if some:
                groups.append((name, some))
        self.groups = groups
        self.viewport().update()

    def state(self, game) -> tuple[str, str]:
        if game.id not in self.states:
            mode = str(self.host.action_for(game)[0])
            job = self.host.app.jobs.state(game.id)
            self.states[game.id] = (mode, f"{job.percent}%" if job is not None else tr("gui_update") if mode in ("update", "ext_update") else self.host.status_text(game))
        return self.states[game.id]

    def seen(self) -> None:
        """Have the chosen game where it can be seen."""
        game, bar = self.host.selected(), self.verticalScrollBar()
        y = next((y for y, g in self.at if game is not None and g.id == game.id), None)
        if y is not None and not bar.value() <= y <= bar.value() + self.h - self.TALL:
            bar.setValue(round(y - self.h / 2))
        self.viewport().update()

    def fold(self, name: str) -> None:
        self.shut ^= {name}
        self.viewport().update()

    def paint(self, c) -> float:
        h, p, y, self.at = self.host, c.p, 0.0, []
        chosen = getattr(h.selected(), "id", "") if not h.at_home else ""
        top, foot = self.verticalScrollBar().value() - self.TALL, self.verticalScrollBar().value() + self.h
        for name, games in self.groups:
            head = QRectF(0, y, self.w, self.TALL)
            shut, near = name in self.shut, c.over(head)
            ink = QColor("#ffffff" if near else "#c3d0da")
            p.fillRect(QRectF(9, head.center().y() - 1, 10, 1.6), ink)
            if shut:
                p.fillRect(QRectF(13.2, head.center().y() - 5.2, 1.6, 10), ink)
            x = 24 + write(p, head.adjusted(24, 0, -8, 0), name.upper(), 12, ink, spacing=1.0) + 5
            write(p, head.adjusted(x, 0, 0, 0), f"({len(games)})", 12, "#626771", spacing=0.6)
            c.hot(head, lambda name=name: self.fold(name))
            y += self.TALL
            if shut:
                continue
            for game in games:
                self.at.append((y, game))
                if top < y < foot:
                    self.line(c, QRectF(0, y, self.w, self.TALL), game, game.id == chosen)
                y += self.TALL
            y += 6
        return y + 10

    def line(self, c, box, game, on) -> None:
        p, (mode, words) = c.p, self.state(game)
        if on:
            p.fillRect(box.adjusted(2, 1, -14, -1), QColor("#3e4e69"))
        elif c.over(box):
            p.fillRect(box.adjusted(2, 1, -14, -1), QColor(255, 255, 255, 14))
        here = mode != "install"
        p.setOpacity(1.0 if here else 0.5)
        if not c.picture(QRectF(26, box.top() + 3, 20, 20), "icon", game=game):
            panel(p, QRectF(26, box.top() + 3, 20, 20), QColor("#3d4450"), 2)
        p.setOpacity(1.0)
        ink = "#ffffff" if on else "#8fce3f" if mode == "stop" else "#45b0e6" if words else INK if here else "#7f858d"
        wide = write(p, box.adjusted(51, 0, -16, 0), game.name, 13, ink)
        if words and mode != "stop":
            write(p, box.adjusted(51 + wide, 0, -16, 0), f" - {words}", 13, "#7cc6ea")
        c.hot(box, lambda: self.host.open_game(game))

    # ── what Steam's list answers to as well ──
    def under(self, e):
        y = e.position().y() + self.verticalScrollBar().value()
        return next((g for top, g in self.at if top <= y < top + self.TALL), None)

    def mousePressEvent(self, e):                                # noqa: N802 – Qt
        game = self.under(e)
        if e.button() == Qt.MouseButton.RightButton and game is not None:
            self.host.game_menu(game, e.globalPosition().toPoint())
            return
        super().mousePressEvent(e)

    def mouseDoubleClickEvent(self, e):                          # noqa: N802 – Qt
        game = self.under(e)
        if game is not None and e.button() == Qt.MouseButton.LeftButton:
            self.host.play(game)

    def keyPressEvent(self, e):                                  # noqa: N802 – Qt
        way = {Qt.Key.Key_Up: -1, Qt.Key.Key_Down: 1}.get(e.key())
        if way is None or not self.at:
            super().keyPressEvent(e)
            return
        games, chosen = [g for _y, g in self.at], getattr(self.host.selected(), "id", "")
        now = next((i for i, g in enumerate(games) if g.id == chosen), -way)
        self.host.open_game(games[max(0, min(len(games) - 1, now + way))])


class GamePage(QWidget):
    """The game's picture with its lettering on it, the bar with Play, a line of links, what it is about and what was written about it."""

    def __init__(self, h):
        super().__init__()
        self.h, self.sizes, self.high, self.soft, self.told = h, {}, {}, {}, {}
        self.page = Canvas(h, self.paint, back=lambda p, r: p.fillRect(r, QColor(PAGE)))
        column((self.page, 1), parent=self)

    def show_game(self, game) -> None:
        self.page.show_game(game)
        if game is None:
            return
        again = self.page.viewport().update
        if game.id not in self.sizes:
            self.sizes[game.id] = ""
            size_on_disk(self.h, game, lambda words, i=game.id: (self.sizes.__setitem__(i, words), again()), until=self)
        if game.id not in self.told:
            self.told[game.id] = []
            news(self.h, [game], lambda some, i=game.id: (self.told.__setitem__(i, some), again()), until=self, about_one=True)
        if game.id not in self.soft:
            self.soft = {game.id: None}
            # So small that nothing is left of it but its colours, and turned over: what Steam lays under the page.
            self.h.picture(game, "hero", 64, 20, lambda pix, i=game.id: (self.soft.__setitem__(i, pix.transformed(QTransform().scale(1, -1)) if not pix.isNull() else None), again()), until=self)

    def paint(self, c) -> float:
        h, p, game = self.h, c.p, c.game
        if game is None:
            return 0
        tall = min(c.w * 0.323, max(240.0, c.h * 0.368))
        hero, soft = QRectF(0, 0, c.w, tall), self.soft.get(game.id)
        if soft is not None:
            p.save()
            p.setOpacity(0.30)
            p.drawPixmap(QRectF(0, tall, c.w, tall * 1.7), soft, QRectF(soft.rect()))
            p.restore()
            g = QLinearGradient(0, tall, 0, tall * 2.7)
            g.setColorAt(0, QColor(36, 40, 47, 90))
            g.setColorAt(1, QColor(PAGE))
            p.fillRect(QRectF(0, tall, c.w, tall * 1.7 + 1), g)
        if not c.picture(hero, "hero"):
            p.fillRect(hero, across(hero, "#3d4450", "#23262e", down=True))
        if not c.picture(QRectF(48, tall * 0.10, c.w * 0.30, tall * 0.80), "logo", whole=True, align=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter):
            write(p, QRectF(48, tall - 90, c.w - 96, 60), game.name, 38, "#ffffff", bold=700)
        self.state(c, tall)
        self.bar(c, tall)
        y = self.links(c, tall + 70) + 20
        # And two columns.
        two = c.w > 820
        side = round(min(504.0, c.w * 0.32)) if two else c.w - 40
        text = c.w - 40 - side - 43 if two else c.w - 40
        left = self.writing(c, 20, y, text)
        right = self.facts(c, 20 + text + 43 if two else 20, y if two else left + 16, side)
        return max(left, right) + 24

    def state(self, c, tall) -> None:
        """What Steam puts into the corner of the picture."""
        words = self.h.status_text(c.game) or (tr("gui_installed_word") if c.mode == "play" else "")
        if words:
            wide = breadth(words.upper(), 11.5) + 14
            box = QRectF(c.w - 16 - wide, 17, wide, 19)
            panel(c.p, box, QColor(20, 24, 30, 90), 0, QColor(255, 255, 255, 40))
            write(c.p, box, words.upper(), 11.5, SOFT, align=MIDDLE)

    def bar(self, c, tall) -> None:
        h, p, game = self.h, c.p, c.game
        p.fillRect(QRectF(0, tall, c.w, 1), QColor(255, 255, 255, 16))
        go, more = QRectF(20, tall + 8, 190, 46), QRectF(213, tall + 8, 25, 46)
        busy = c.mode in ("stop", "progress", "install", "update", "ext_update", "gate")
        first, second = ("#47bfff", "#1a6fe0") if busy else ("#4fc82f", "#18b14e")
        if c.mode in ("busy", "stopping", "disabled"):
            first = second = "#3d4450"
        lit = c.over(go)

        def green(box, over):
            g = QLinearGradient(go.topLeft(), go.topRight())
            g.setColorAt(0, QColor(first).lighter(118 if over else 100))
            g.setColorAt(1, QColor(second).lighter(118 if over else 100))
            panel(p, box, g, 2)
        if c.share >= 0:
            panel(p, go, QColor("#3d4450"), 2)
            green(QRectF(go.left(), go.top(), go.width() * c.share, go.height()), lit)
        else:
            green(go, lit)
        words = c.words.upper()
        size = 18 if breadth(words, 18, spacing=1) < 130 else 14
        x = go.center().x() - (breadth(words, size, 500, spacing=1) + 27) / 2
        if c.mode == "play":
            triangle(p, QPointF(x + 7, go.center().y()), 15, "#ffffff")
        else:
            sign(p, {"stop": "close", "install": "download", "progress": "download", "update": "download", "ext_update": "refresh"}.get(c.mode, "play"), QPointF(x + 7, go.center().y()), 18, "#ffffff", 2.8)
        write(p, QRectF(x + 27, go.top(), go.right() - x - 28, 46), words, size, "#ffffff", bold=500, spacing=1)
        c.hot(go, c.play, h.status_text(game))
        green(more, c.over(more)) if c.share < 0 else panel(p, more, QColor("#3d4450"), 2)
        m = more.center()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#ffffff"))
        p.drawPolygon(QPolygonF([QPointF(m.x() - 6, m.y() - 1.5), QPointF(m.x() + 6, m.y() - 1.5), QPointF(m.x(), m.y() + 4.5)]))
        c.hot(more, lambda: h.game_menu(game, QCursor.pos()), tr("gui_more_word"))
        x = 266.0
        saved = save_state(h, game) or ("", "")
        for icon, title, value in (("disk", tr("gui_size_on_disk"), self.sizes.get(game.id) or ""), ("", tr("gui_last_played"), last_played(h, game)), ("clock", tr("gui_playtime"), played(game)),
                                   ("cloud", tr("save_caption"), saved[0])):
            if not value:
                continue
            inset = 34 if icon else 0
            wide = inset + max(breadth(title.upper(), 13, spacing=1.0), breadth(value, 13)) + 28
            if x + wide > c.w - 190:
                break
            if icon == "clock":
                dial(p, QPointF(x + 11, tall + 30), 23, SOFT, "#26282f")
            elif icon:
                sign(p, icon, QPointF(x + 11, tall + 30), 23, saved[1] if icon == "cloud" else SOFT, 2.0)
            write(p, QRectF(x + inset, tall + 12, wide, 20), title.upper(), 13, SOFT, spacing=1.0)
            write(p, QRectF(x + inset, tall + 29, wide, 20), value, 13, FAINT)
            x += wide
        x, loved, hole = c.w - 20 - 32 - 3 * 42, h.is_favorite(game), "#3b3e45"
        for draw, run, tip in ((lambda p, m, ink: cog(p, m, 18, ink, hole), lambda: h.open("properties", game), tr("gui_properties")),
                               (lambda p, m, ink: sign(p, "image", m, 19, ink, 2.2), lambda: h.open("artwork", game), tr("gui_edit_artwork")),
                               (lambda p, m, ink: told(p, m, 19, ink, hole), lambda: h.show_details(""), tr("gui_all_details")),
                               (lambda p, m, ink: heart(p, m, 20, "#ff5c6c" if loved else ink), lambda: (h.favorite(game), c.viewport().update()), tr("menu_unfavorite" if loved else "menu_favorite"))):
            b = QRectF(x, tall + 15, 32, 32)
            panel(p, b, QColor(255, 255, 255, 62 if c.over(b) else 26), 3)
            draw(p, b.center(), "#ffffff" if c.over(b) else "#c9ccd0")
            c.hot(b, run, tip)
            x += 42

    def links(self, c, y) -> float:
        h, p, game = self.h, c.p, c.game
        box = QRectF(20, y, c.w - 40, 38)
        panel(p, box, QColor(255, 255, 255, 9), 0, QColor(255, 255, 255, 20))
        links = [(tr("gui_edit_metadata"), lambda: h.open("description", game)), *((name, lambda name=name: h.show_details(name)) for name in h.tabs()), (tr("gui_logs"), lambda: h.open("logs", game.id))]
        if game.is_steam:
            page = f"https://steamcommunity.com/app/{game.appid}"
            links = [(tr("menu_steam_store"), lambda: h.window.open_url(f"https://store.steampowered.com/app/{game.appid}")), *links,
                     *((words, lambda to=to: h.window.open_url(to)) for words, to in (("Community Hub", page), ("Guides", f"{page}/guides"), ("Workshop", f"{page}/workshop"), ("Discussions", f"{page}/discussions")))]
        widths = [breadth(words, 13) for words, _run in links]
        apart = max(26.0, min(68.0, (box.width() - 44 - sum(widths)) / max(1, len(links) - 1)))
        x = box.left() + 22
        for (words, run), wide in zip(links, widths, strict=True):
            b = QRectF(x - 8, y + 4, wide + 16, 30)
            if b.right() > box.right() - 6:
                break
            write(p, b, words, 13, "#ffffff" if c.over(b) else FAINT, align=MIDDLE)
            c.hot(b, run)
            x += wide + apart
        return box.bottom()

    @staticmethod
    def caption(c, x, y, wide, words, rule=False) -> float:
        at = x + write(c.p, QRectF(x, y, wide, 22), words.upper(), 14, "#94a1a6", spacing=1.3) + 9
        if rule:
            c.p.fillRect(QRectF(at, y + 11, max(0.0, x + wide - at), 1), QColor(255, 255, 255, 34))
        return y + 28

    def writing(self, c, x, y, wide) -> float:
        p, game = c.p, c.game
        y = self.caption(c, x, y, wide, tr("gui_about_this_game"))
        words = None if description(game) else tr("gui_no_data")
        high = self.high.get(game.id, 60.0)                      # as tall as it was the last time it was painted
        panel(p, QRectF(x, y, wide, high + 24), QColor(16, 20, 26, 70), 0)
        now = c.prose(QRectF(x + 12, y + 12, wide - 24, 0), 14, "#acb2b8", link="#66c0f4", heading=INK, spacing=1.55, words=words)
        if now != high:
            self.high = {game.id: now}
            high = now
            c.viewport().update()
        y += high + 24 + 22
        some = self.told.get(game.id) or []
        if some:
            y = self.caption(c, x, y, wide, tr("gui_activity"))
        day = ""
        for i, one in enumerate(some):
            if ago(one.when) != day:
                day = ago(one.when)
                y = self.caption(c, x, y + 4, wide, day, rule=True)
            box = QRectF(x, y, wide, 158)
            near = c.over(box)
            if i == 0:                                           # the newest, as Steam has a large update
                g = QLinearGradient(box.topLeft(), box.topRight())
                g.setColorAt(0, QColor("#24394a"))
                g.setColorAt(1, QColor("#1d394f" if not near else "#28506f"))
                panel(p, box, g, 0, QColor("#1a92e8"))
                p.fillRect(QRectF(x - 2, y, 4, 158), QColor(BLUE))
            else:
                panel(p, box, QColor(255, 255, 255, 26 if near else 13), 0)
            left = x + 16
            if one.picture and wide > 560:
                shot = QRectF(x + 3, y + 1, min(278.0, wide * 0.36), 156)
                if c.file(shot, one.picture):
                    left = shot.right() + 16
            write(p, QRectF(left, y + 16, x + wide - left - 14, 22), (tr("gui_whats_new") if i == 0 else tr("gui_updates_word")).upper(), 13, "#289cff" if i == 0 else FAINT, bold=600, spacing=0.4)
            write(p, QRectF(left, y + 39, x + wide - left - 14, 26), one.title, 18, "#ffffff" if near else "#cccccc")
            c.para(QRectF(left, y + 70, x + wide - left - 20, 0), one.words, 13, FAINT, lines=4)
            c.hot(box, lambda one=one: self.h.window.open_url(one.url), one.url)
            y += 158 + 14
        return y

    def facts(self, c, x, y, wide) -> float:
        p, game, known = c.p, c.game, details(c.game)
        y = self.caption(c, x, y, wide, tr("gui_details_word"))
        rows = [(tr("gui_platform_label"), "Windows" if game.platform == "windows" else "Linux"), (tr("gui_library_label"), "Steam" if game.is_steam else "Playrax"),
                *((tr(k), ", ".join(known.get(n, []))) for n, k in (("developers", "gui_developer"), ("publishers", "gui_publisher"), ("genres", "gui_genres"),
                                                                   ("game_modes", "gui_game_modes"), ("player_perspectives", "gui_perspectives"), ("themes", "gui_themes"))), (tr("gui_released"), release_year(game))]
        rows = [(title, value) for title, value in rows if value]
        need = sum(c.para(QRectF(x + 140, y, wide - 162, 0), value, 13, "#00000000") + 9 for _title, value in rows)
        box = QRectF(x, y, wide, need + 32)
        g = QLinearGradient(box.topLeft(), box.bottomRight())
        g.setColorAt(0, QColor(255, 255, 255, 14))
        g.setColorAt(1, QColor(255, 255, 255, 26))
        panel(p, box, g, 0, QColor(255, 255, 255, 22))
        at = y + 18
        for title, value in rows:
            write(p, QRectF(x + 22, at, 116, 19), title, 13, FAINT)
            at += c.para(QRectF(x + 140, at, wide - 162, 0), value, 13, INK) + 9
        return box.bottom() + 16
